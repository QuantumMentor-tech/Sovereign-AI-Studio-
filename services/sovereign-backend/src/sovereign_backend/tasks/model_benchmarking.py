"""
Production task: models.benchmark-profile — Step 37.
Runs bounded local benchmarks (quick, standard, extended) against a model profile,
observing only owned process resources, computing statistical summaries, calibrating
resource estimates, and never persisting or logging prompts or generated outputs.
"""
from __future__ import annotations
import logging
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional, TYPE_CHECKING

from sovereign_backend.benchmarking.calibration import compute_calibration
from sovereign_backend.benchmarking.models import (
    BENCHMARK_DEFINITION_VERSION,
    BenchmarkResultRecord,
    MetricConfidence,
    bucket_logical_cores,
    bucket_total_memory_bytes,
)
from sovereign_backend.benchmarking.output_validation import validate_benchmark_output
from sovereign_backend.benchmarking.repository import BenchmarkRepository
from sovereign_backend.benchmarking.resource_observers import (
    BoundedResourceSampler,
    get_platform_observer,
    observe_accelerator_memory_bytes,
)
from sovereign_backend.benchmarking.statistics import compute_metric_summary
from sovereign_backend.benchmarking.suites import get_prompts_for_suite, get_suite

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

__all__ = ["benchmark_profile"]

logger = logging.getLogger(__name__)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _estimate_prompt_tokens(text: str) -> int:
    return max(1, (len(text.encode("utf-8")) + 2) // 3)


def _build_result_record(
    *,
    benchmark_run_id: str,
    metric_name: str,
    metric_unit: str,
    confidence: MetricConfidence,
    values: list[float],
    scalar_value: Optional[float] = None,
    warning_codes: tuple[str, ...] = (),
) -> BenchmarkResultRecord:
    summary = compute_metric_summary(values)
    val = scalar_value
    if val is None and summary.sample_count > 0:
        val = summary.median_value if summary.sample_count > 1 else summary.mean_value
    return BenchmarkResultRecord(
        benchmark_result_id=str(uuid.uuid4()),
        benchmark_run_id=benchmark_run_id,
        metric_name=metric_name,
        metric_value=round(val, 4) if val is not None else None,
        metric_unit=metric_unit,
        confidence=confidence if (val is not None or summary.sample_count > 0) else "unavailable",
        sample_count=summary.sample_count,
        minimum_value=summary.minimum_value,
        maximum_value=summary.maximum_value,
        mean_value=summary.mean_value,
        median_value=summary.median_value,
        standard_deviation=summary.standard_deviation,
        warning_codes=warning_codes,
        created_at=_now(),
    )


async def benchmark_profile(
    parameters: dict[str, Any],
    ctx: "ExecutionContext | None" = None,
) -> dict[str, Any]:
    """
    Execute a bounded local benchmark for a model profile.
    Never persists or logs benchmark prompts or generated outputs.
    """
    profile_id = str(parameters.get("profile_id") or "")
    suite_id = str(parameters.get("suite") or "quick")
    db_path_str = str(parameters.get("db_path") or "")
    benchmark_run_id = str(parameters.get("benchmark_run_id") or "")
    coordinator_ref = ctx.runtime_coordinator if ctx else None

    if not profile_id or not db_path_str:
        return {"status": "failed", "error": "Missing required parameters"}

    try:
        suite = get_suite(suite_id)
    except ValueError as exc:
        return {"status": "failed", "error": str(exc)}

    db_path = Path(db_path_str)
    repo = BenchmarkRepository(db_path)

    def _is_cancelled() -> bool:
        if ctx is not None and ctx.is_cancellation_requested():
            return True
        if benchmark_run_id:
            current = repo.get_run(benchmark_run_id)
            if current is not None and current.state in ("cancelling", "cancelled"):
                return True
        return False

    if ctx:
        ctx.report_progress(
            stage="validating",
            message="Validating profile and benchmark suite…",
            completed=0,
            total=suite.warmup_runs + suite.measured_runs + 2,
            percentage=0,
        )

    from sovereign_backend.model_profiles.service import ModelProfileService
    profile_svc = ModelProfileService(db_path)
    profile = profile_svc.get_profile(profile_id)
    if profile is None:
        if benchmark_run_id:
            repo.update_run_state(
                benchmark_run_id, "failed", completed_at=_now(), failure_code="profile-not-found"
            )
        return {"status": "failed", "error": "Profile not found", "profile_id": profile_id}

    if profile.status == "archived":
        if benchmark_run_id:
            repo.update_run_state(
                benchmark_run_id, "failed", completed_at=_now(), failure_code="profile-archived"
            )
        return {"status": "failed", "error": "Cannot benchmark archived profile", "profile_id": profile_id}

    # Ensure benchmark run record exists
    if not benchmark_run_id:
        variant = profile_svc._repo.get_variant(profile.model_id)
        variant_id = variant.get("variant_id") if isinstance(variant, dict) else getattr(variant, "variant_id", None)
        tier = None
        core_bucket = None
        mem_bucket = None
        try:
            from sovereign_backend.hardware.service import HardwareService
            hw_svc = HardwareService(db_path)
            hw = hw_svc.get_latest_snapshot()
            if hw is not None:
                tier = getattr(hw, "resource_tier", None)
                core_bucket = bucket_logical_cores(getattr(hw, "logical_cores", None))
                mem_bucket = bucket_total_memory_bytes(getattr(hw, "total_memory_bytes", None))
        except Exception:
            pass

        run_rec = repo.create_run(
            model_id=profile.model_id,
            model_variant_id=variant_id,
            model_profile_id=profile.profile_id,
            runtime_adapter_id=profile.runtime_adapter_id,
            benchmark_suite=suite.suite_id,
            benchmark_definition_version=BENCHMARK_DEFINITION_VERSION,
            state="queued",
            profile_revision=profile.revision,
            resource_tier=tier,
            logical_core_bucket=core_bucket,
            memory_bucket=mem_bucket,
            compute_backend_hint=profile.compute_mode,
        )
        benchmark_run_id = run_rec.benchmark_run_id

    if _is_cancelled():
        repo.update_run_state(
            benchmark_run_id, "cancelled", completed_at=_now(), failure_code="cancelled-before-start"
        )
        return {"status": "cancelled", "benchmark_run_id": benchmark_run_id}

    # Reserve runtime coordinator
    lock_acquired = False
    if coordinator_ref is not None:
        if not coordinator_ref._execution_lock.acquire(blocking=False):
            repo.update_run_state(
                benchmark_run_id, "failed", completed_at=_now(), failure_code="runtime-busy"
            )
            return {
                "status": "failed",
                "error": "Runtime is busy with another operation",
                "benchmark_run_id": benchmark_run_id,
            }
        lock_acquired = True
        coordinator_ref._active_job_id = benchmark_run_id
        coordinator_ref._active_model_id = profile.model_id
        coordinator_ref._active_adapter_id = profile.runtime_adapter_id
        coordinator_ref._state = "busy"

    observer = get_platform_observer()
    sampler = BoundedResourceSampler(
        observer,
        accelerator_probe=lambda: observe_accelerator_memory_bytes(),
    )

    try:
        repo.update_run_state(benchmark_run_id, "preparing")
        if ctx:
            ctx.report_progress(
                stage="preparing-runtime",
                message="Preparing runtime adapter…",
                completed=1,
                total=suite.warmup_runs + suite.measured_runs + 2,
                percentage=5,
            )

        if coordinator_ref is None:
            repo.update_run_state(
                benchmark_run_id, "failed", completed_at=_now(), failure_code="runtime-unavailable"
            )
            return {"status": "failed", "error": "Runtime coordinator unavailable", "benchmark_run_id": benchmark_run_id}

        adapter = coordinator_ref._registry.get(profile.runtime_adapter_id)
        if adapter is None:
            repo.update_run_state(
                benchmark_run_id, "failed", completed_at=_now(), failure_code="adapter-not-found"
            )
            return {"status": "failed", "error": "Runtime adapter not found", "benchmark_run_id": benchmark_run_id}

        source_path = coordinator_ref._get_model_source_path(profile.model_id)
        if not source_path:
            repo.update_run_state(
                benchmark_run_id, "failed", completed_at=_now(), failure_code="model-source-missing"
            )
            return {"status": "failed", "error": "Model source unavailable", "benchmark_run_id": benchmark_run_id}

        from sovereign_backend.runtime.models import GenerateOnceRequest, RuntimeProfileOptions
        profile_options = RuntimeProfileOptions(
            compute_mode=profile.compute_mode,
            context_size=profile.context_size,
            cpu_threads=profile.cpu_threads,
            batch_size=profile.batch_size,
            gpu_offload_layers=profile.gpu_offload_layers,
            memory_map_enabled=profile.memory_map_enabled,
            memory_lock_enabled=profile.memory_lock_enabled,
            execution_timeout_seconds=profile.execution_timeout_seconds,
        )

        # Prepare timing
        prep_start = time.perf_counter()
        probe_res = adapter.probe()
        if probe_res.availability_state != "supported":
            repo.update_run_state(
                benchmark_run_id,
                "failed",
                completed_at=_now(),
                failure_code="runtime-not-available",
                runtime_version=probe_res.runtime_version,
            )
            return {
                "status": "failed",
                "error": "Runtime adapter is not available",
                "benchmark_run_id": benchmark_run_id,
            }
        runtime_prepare_ms = (time.perf_counter() - prep_start) * 1000.0
        repo.update_run_state(
            benchmark_run_id,
            "warming-up",
            runtime_version=probe_res.runtime_version,
        )

        sampler.start()
        bench_deadline = time.monotonic() + float(suite.max_total_duration_seconds)
        total_steps = suite.warmup_runs + suite.measured_runs + 2
        completed_steps = 1

        cold_start_ms: Optional[float] = None
        warm_start_values: list[float] = []
        ttft_values: list[float] = []
        prompt_token_values: list[float] = []
        gen_token_values: list[float] = []
        prompt_tps_values: list[float] = []
        gen_tps_values: list[float] = []
        total_gen_ms_values: list[float] = []
        output_limit_all_respected = True
        validation_warnings: list[str] = []

        def _execute_one(prompt_spec, is_warmup: bool) -> tuple[bool, Optional[str]]:
            nonlocal cold_start_ms, output_limit_all_respected
            if _is_cancelled():
                return False, "cancelled"
            if time.monotonic() > bench_deadline:
                return False, "timed-out"

            req = GenerateOnceRequest(
                model_id=profile.model_id,
                prompt=prompt_spec.prompt_text,
                maximum_new_tokens=suite.max_new_tokens,
                temperature=0.0,
                seed=42,
            )
            first_token_time: Optional[float] = None
            chunks: list[str] = []

            def _on_delta(delta_text: str) -> None:
                nonlocal first_token_time
                if first_token_time is None and delta_text:
                    first_token_time = time.perf_counter()
                if delta_text:
                    chunks.append(delta_text)

            run_start = time.perf_counter()
            if hasattr(adapter, "generate_stream"):
                res = adapter.generate_stream(
                    benchmark_run_id,
                    req,
                    source_path,
                    ctx,
                    on_delta=_on_delta,
                    profile_options=profile_options,
                )
            else:
                res = adapter.generate_once(
                    benchmark_run_id,
                    req,
                    source_path,
                    ctx,
                    profile_options=profile_options,
                )
            run_end = time.perf_counter()
            total_ms = max(0.01, (run_end - run_start) * 1000.0)

            if res.finish_reason == "cancelled" or _is_cancelled():
                return False, "cancelled"
            if res.finish_reason in ("timeout", "timed-out"):
                return False, "timed-out"
            if res.finish_reason == "runtime-error":
                return False, "runtime-error"

            ttft_ms = (
                (first_token_time - run_start) * 1000.0
                if first_token_time is not None
                else total_ms
            )

            assembled = "".join(chunks) if chunks else (res.text or "")
            val = validate_benchmark_output(
                assembled,
                validation_kind=prompt_spec.validation_kind,
                max_new_tokens=suite.max_new_tokens,
                reported_generated_tokens=res.generated_token_count,
            )
            # Discard generated text immediately — never store or log
            chunks.clear()
            del assembled

            if not val.output_limit_respected:
                output_limit_all_respected = False
            for w in val.warnings:
                if w not in validation_warnings:
                    validation_warnings.append(w)

            if is_warmup:
                if cold_start_ms is None:
                    cold_start_ms = total_ms
            else:
                warm_start_values.append(ttft_ms)
                ttft_values.append(ttft_ms)
                total_gen_ms_values.append(total_ms)

                p_tokens = float(_estimate_prompt_tokens(prompt_spec.prompt_text))
                prompt_token_values.append(p_tokens)
                if ttft_ms > 0:
                    prompt_tps_values.append(p_tokens / (ttft_ms / 1000.0))

                g_tokens = float(res.generated_token_count or 0)
                if g_tokens > 0:
                    gen_token_values.append(g_tokens)
                    decode_s = max(0.001, (total_ms - ttft_ms) / 1000.0)
                    gen_tps_values.append(g_tokens / decode_s)

            return True, None

        # Warm-up runs
        warmup_prompt = suite.prompts[0]
        for idx in range(suite.warmup_runs):
            if ctx:
                ctx.report_progress(
                    stage="warming-up",
                    message=f"Running warm-up {idx + 1} of {suite.warmup_runs}…",
                    completed=completed_steps,
                    total=total_steps,
                    percentage=int((completed_steps / total_steps) * 100),
                )
            ok, err_code = _execute_one(warmup_prompt, is_warmup=True)
            if not ok:
                cancel_start = time.perf_counter()
                obs = sampler.stop()
                cancel_ms = (time.perf_counter() - cancel_start) * 1000.0
                final_state = "cancelled" if err_code == "cancelled" else (
                    "timed-out" if err_code == "timed-out" else "failed"
                )
                repo.update_run_state(
                    benchmark_run_id, final_state, completed_at=_now(), failure_code=err_code
                )
                if err_code == "cancelled":
                    repo.save_results(benchmark_run_id, [
                        _build_result_record(
                            benchmark_run_id=benchmark_run_id,
                            metric_name="cancellation_response_ms",
                            metric_unit="ms",
                            confidence="measured",
                            values=[cancel_ms],
                        ),
                    ])
                return {"status": final_state, "benchmark_run_id": benchmark_run_id, "error": err_code}
            completed_steps += 1

        # Measured runs
        repo.update_run_state(benchmark_run_id, "running")
        measured_prompts = get_prompts_for_suite(suite.suite_id)
        for idx, p_spec in enumerate(measured_prompts):
            if ctx:
                ctx.report_progress(
                    stage="measuring",
                    message=f"Running measured pass {idx + 1} of {suite.measured_runs}…",
                    completed=completed_steps,
                    total=total_steps,
                    percentage=int((completed_steps / total_steps) * 100),
                )
            ok, err_code = _execute_one(p_spec, is_warmup=False)
            if not ok:
                cancel_start = time.perf_counter()
                obs = sampler.stop()
                cancel_ms = (time.perf_counter() - cancel_start) * 1000.0
                final_state = "cancelled" if err_code == "cancelled" else (
                    "timed-out" if err_code == "timed-out" else "failed"
                )
                repo.update_run_state(
                    benchmark_run_id, final_state, completed_at=_now(), failure_code=err_code
                )
                if err_code == "cancelled":
                    repo.save_results(benchmark_run_id, [
                        _build_result_record(
                            benchmark_run_id=benchmark_run_id,
                            metric_name="cancellation_response_ms",
                            metric_unit="ms",
                            confidence="measured",
                            values=[cancel_ms],
                        ),
                    ])
                return {"status": final_state, "benchmark_run_id": benchmark_run_id, "error": err_code}
            completed_steps += 1

        # Stop observers and measure cleanup
        if ctx:
            ctx.report_progress(
                stage="observing-resources",
                message="Finalizing resource observations…",
                completed=completed_steps,
                total=total_steps,
                percentage=int((completed_steps / total_steps) * 100),
            )
        cleanup_start = time.perf_counter()
        obs_summary = sampler.stop()
        adapter.dispose()
        runtime_cleanup_ms = (time.perf_counter() - cleanup_start) * 1000.0

        if ctx:
            ctx.report_progress(
                stage="saving-results",
                message="Saving statistical results and calibration…",
                completed=completed_steps,
                total=total_steps,
                percentage=95,
            )

        results: list[BenchmarkResultRecord] = [
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="runtime_prepare_ms",
                metric_unit="ms",
                confidence="measured",
                values=[runtime_prepare_ms],
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="cold_start_ms",
                metric_unit="ms",
                confidence="measured" if cold_start_ms is not None else "unavailable",
                values=[cold_start_ms] if cold_start_ms is not None else [],
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="warm_start_ms",
                metric_unit="ms",
                confidence="measured" if warm_start_values else "unavailable",
                values=warm_start_values,
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="time_to_first_token_ms",
                metric_unit="ms",
                confidence="measured",
                values=ttft_values,
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="prompt_token_count",
                metric_unit="tokens",
                confidence="estimated",
                values=prompt_token_values,
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="generated_token_count",
                metric_unit="tokens",
                confidence="runtime-reported" if gen_token_values else "unavailable",
                values=gen_token_values,
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="prompt_tokens_per_second",
                metric_unit="tokens/s",
                confidence="estimated" if prompt_tps_values else "unavailable",
                values=prompt_tps_values,
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="generation_tokens_per_second",
                metric_unit="tokens/s",
                confidence="runtime-reported" if gen_tps_values else "unavailable",
                values=gen_tps_values,
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="total_generation_ms",
                metric_unit="ms",
                confidence="measured",
                values=total_gen_ms_values,
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="peak_memory_bytes",
                metric_unit="bytes",
                confidence=obs_summary.memory_confidence,
                values=[float(obs_summary.peak_memory_bytes)]
                if obs_summary.peak_memory_bytes is not None
                else [],
                warning_codes=obs_summary.warnings,
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="steady_memory_bytes",
                metric_unit="bytes",
                confidence=obs_summary.memory_confidence,
                values=[float(obs_summary.steady_memory_bytes)]
                if obs_summary.steady_memory_bytes is not None
                else [],
                warning_codes=obs_summary.warnings,
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="accelerator_peak_memory_bytes",
                metric_unit="bytes",
                confidence=obs_summary.accelerator_confidence,
                values=[float(obs_summary.accelerator_peak_memory_bytes)]
                if obs_summary.accelerator_peak_memory_bytes is not None
                else [],
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="output_limit_respected",
                metric_unit="boolean",
                confidence="measured",
                values=[1.0 if output_limit_all_respected else 0.0],
                warning_codes=tuple(validation_warnings),
            ),
            _build_result_record(
                benchmark_run_id=benchmark_run_id,
                metric_name="runtime_cleanup_ms",
                metric_unit="ms",
                confidence="measured",
                values=[runtime_cleanup_ms],
            ),
        ]

        repo.save_results(benchmark_run_id, results)

        # Resource calibration when peak memory was observed
        if obs_summary.peak_memory_bytes is not None:
            mem_est = profile_svc.estimate_memory(profile.model_id, profile.context_size)
            predicted = mem_est.estimated_recommended_bytes if mem_est is not None else None
            cal = compute_calibration(
                model_profile_id=profile.profile_id,
                profile_revision=profile.revision,
                benchmark_run_id=benchmark_run_id,
                predicted_peak_memory_bytes=predicted,
                observed_peak_memory_bytes=obs_summary.peak_memory_bytes,
                sample_count=obs_summary.sample_count,
            )
            if cal is not None:
                repo.save_calibration(cal)

        repo.update_run_state(benchmark_run_id, "completed", completed_at=_now())

        if ctx:
            ctx.report_progress(
                stage="completed",
                message="Benchmark completed.",
                completed=total_steps,
                total=total_steps,
                percentage=100,
            )

        return {
            "status": "completed",
            "benchmark_run_id": benchmark_run_id,
            "model_profile_id": profile_id,
            "benchmark_suite": suite.suite_id,
            "metric_count": len(results),
        }
    except Exception as exc:
        logger.warning(
            '{"event": "benchmark_failed", "run_id": "%s", "error": "%s"}',
            benchmark_run_id,
            type(exc).__name__,
        )
        repo.update_run_state(
            benchmark_run_id,
            "failed",
            completed_at=_now(),
            failure_code=type(exc).__name__,
        )
        return {
            "status": "failed",
            "benchmark_run_id": benchmark_run_id,
            "error": type(exc).__name__,
        }
    finally:
        if sampler.is_active():
            sampler.stop()
        if lock_acquired and coordinator_ref is not None:
            coordinator_ref._active_job_id = None
            coordinator_ref._active_model_id = None
            coordinator_ref._active_adapter_id = None
            coordinator_ref._state = "available"
            coordinator_ref._execution_lock.release()
