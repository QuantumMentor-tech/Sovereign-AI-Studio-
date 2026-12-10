"""
Benchmarking service — Step 37.
Handles suite listing, run queries, profile summaries, calibration refresh,
and comparison eligibility without quality scores or leaderboards.
"""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.benchmarking.models import (
    TERMINAL_BENCHMARK_STATES,
    BenchmarkComparisonItem,
    BenchmarkComparisonResult,
    BenchmarkResultRecord,
    BenchmarkRunRecord,
    BenchmarkSuiteDefinition,
    ProfileBenchmarkSummary,
    ResourceCalibrationRecord,
)
from sovereign_backend.benchmarking.recommendations import generate_benchmark_recommendations
from sovereign_backend.benchmarking.repository import BenchmarkRepository
from sovereign_backend.benchmarking.suites import list_suites

__all__ = ["BenchmarkService"]


class BenchmarkService:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms
        self._repo = BenchmarkRepository(db_path, busy_timeout_ms=busy_timeout_ms)

    @property
    def repository(self) -> BenchmarkRepository:
        return self._repo

    def list_suites(self) -> tuple[BenchmarkSuiteDefinition, ...]:
        return list_suites()

    def get_run(self, benchmark_run_id: str) -> Optional[BenchmarkRunRecord]:
        return self._repo.get_run(benchmark_run_id)

    def get_run_with_results(
        self,
        benchmark_run_id: str,
    ) -> Optional[tuple[BenchmarkRunRecord, list[BenchmarkResultRecord]]]:
        run = self._repo.get_run(benchmark_run_id)
        if run is None:
            return None
        results = self._repo.list_results(benchmark_run_id)
        return run, results

    def list_runs(
        self,
        *,
        model_id: Optional[str] = None,
        model_profile_id: Optional[str] = None,
        benchmark_suite: Optional[str] = None,
        state: Optional[str] = None,
        runtime_adapter_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[BenchmarkRunRecord]:
        return self._repo.list_runs(
            model_id=model_id,
            model_profile_id=model_profile_id,
            benchmark_suite=benchmark_suite,
            state=state,
            runtime_adapter_id=runtime_adapter_id,
            limit=limit,
            offset=offset,
        )

    def cancel_run(self, benchmark_run_id: str) -> Optional[BenchmarkRunRecord]:
        run = self._repo.get_run(benchmark_run_id)
        if run is None:
            return None
        if run.state in TERMINAL_BENCHMARK_STATES:
            return run
        if run.state == "queued":
            return self._repo.update_run_state(
                benchmark_run_id,
                "cancelled",
                completed_at=datetime.now(timezone.utc).isoformat(),
                failure_code="cancelled-before-start",
            )
        return self._repo.update_run_state(benchmark_run_id, "cancelling")

    def list_calibrations(self, model_profile_id: str) -> list[ResourceCalibrationRecord]:
        return self._repo.list_calibrations(model_profile_id)

    def get_profile_summary(self, model_profile_id: str) -> ProfileBenchmarkSummary:
        runs = self._repo.list_runs(model_profile_id=model_profile_id, limit=100)
        completed = [r for r in runs if r.state == "completed"]
        latest_completed = completed[0] if completed else None
        latest_run = runs[0] if runs else None

        latest_results: tuple[BenchmarkResultRecord, ...] = ()
        if latest_completed is not None:
            latest_results = tuple(self._repo.list_results(latest_completed.benchmark_run_id))

        latest_cal = self._repo.get_latest_calibration(model_profile_id)

        recs = ()
        if latest_completed is not None:
            from sovereign_backend.model_profiles.service import ModelProfileService
            profile_svc = ModelProfileService(self._db_path, busy_timeout_ms=self._busy_timeout_ms)
            profile = profile_svc.get_profile(model_profile_id)
            if profile is not None:
                recs = generate_benchmark_recommendations(
                    context_size=profile.context_size,
                    batch_size=profile.batch_size,
                    gpu_offload_layers=profile.gpu_offload_layers,
                    execution_timeout_seconds=profile.execution_timeout_seconds,
                    results=latest_results,
                )

        return ProfileBenchmarkSummary(
            model_profile_id=model_profile_id,
            total_runs=len(runs),
            completed_runs=len(completed),
            latest_run=latest_run,
            latest_results=latest_results,
            latest_calibration=latest_cal,
            recommendations=recs,
        )

    def refresh_resource_estimate(self, model_profile_id: str) -> Optional[dict]:
        from sovereign_backend.model_profiles.service import ModelProfileService
        profile_svc = ModelProfileService(self._db_path, busy_timeout_ms=self._busy_timeout_ms)
        profile = profile_svc.get_profile(model_profile_id)
        if profile is None:
            return None
        mem_est = profile_svc.estimate_memory(profile.model_id, profile.context_size)

        cal = self._repo.get_latest_calibration(model_profile_id)
        now_iso = datetime.now(timezone.utc).isoformat()
        cal_active = cal is not None and cal.expires_at > now_iso

        return {
            "model_profile_id": model_profile_id,
            "base_estimate": {
                "estimated_minimum_bytes": mem_est.estimated_minimum_bytes,
                "estimated_recommended_bytes": mem_est.estimated_recommended_bytes,
                "confidence": mem_est.confidence,
                "assumptions": list(mem_est.assumptions),
            },
            "calibration": {
                "calibration_id": cal.calibration_id,
                "profile_revision": cal.profile_revision,
                "benchmark_run_id": cal.benchmark_run_id,
                "predicted_peak_memory_bytes": cal.predicted_peak_memory_bytes,
                "observed_peak_memory_bytes": cal.observed_peak_memory_bytes,
                "calibrated_minimum_bytes": cal.calibrated_minimum_bytes,
                "calibrated_recommended_bytes": cal.calibrated_recommended_bytes,
                "calibration_ratio": cal.calibration_ratio,
                "confidence": cal.confidence,
                "sample_count": cal.sample_count,
                "created_at": cal.created_at,
                "expires_at": cal.expires_at,
                "is_expired": not cal_active,
            } if cal is not None else None,
        }

    def compare_runs(
        self,
        benchmark_run_ids: list[str],
        *,
        allow_variant_comparison: bool = False,
    ) -> BenchmarkComparisonResult:
        if len(benchmark_run_ids) < 2:
            return BenchmarkComparisonResult(
                eligible=False,
                reason="At least two completed benchmark runs are required for comparison.",
            )

        runs: list[BenchmarkRunRecord] = []
        for rid in benchmark_run_ids:
            run = self._repo.get_run(rid)
            if run is None:
                return BenchmarkComparisonResult(
                    eligible=False,
                    reason=f"Benchmark run not found: {rid}",
                )
            if run.state != "completed":
                return BenchmarkComparisonResult(
                    eligible=False,
                    reason="Only completed benchmark runs may be compared.",
                )
            runs.append(run)

        first = runs[0]
        for run in runs[1:]:
            if run.benchmark_definition_version != first.benchmark_definition_version:
                return BenchmarkComparisonResult(
                    eligible=False,
                    reason="Runs use different benchmark definition versions.",
                )
            if run.benchmark_suite != first.benchmark_suite:
                return BenchmarkComparisonResult(
                    eligible=False,
                    reason="Runs use different benchmark suites.",
                )
            if run.runtime_adapter_id != first.runtime_adapter_id:
                return BenchmarkComparisonResult(
                    eligible=False,
                    reason="Runs use different runtime adapter families.",
                )
            if not allow_variant_comparison and run.model_id != first.model_id:
                return BenchmarkComparisonResult(
                    eligible=False,
                    reason="Runs target different models without variant comparison enabled.",
                )

        items: list[BenchmarkComparisonItem] = []
        for run in runs:
            res_list = self._repo.list_results(run.benchmark_run_id)
            valid_conf = any(r.confidence != "unavailable" for r in res_list)
            if not valid_conf:
                return BenchmarkComparisonResult(
                    eligible=False,
                    reason="One or more runs have no valid measured or runtime-reported metrics.",
                )
            items.append(
                BenchmarkComparisonItem(
                    benchmark_run_id=run.benchmark_run_id,
                    model_id=run.model_id,
                    model_profile_id=run.model_profile_id,
                    runtime_adapter_id=run.runtime_adapter_id,
                    benchmark_suite=run.benchmark_suite,
                    benchmark_definition_version=run.benchmark_definition_version,
                    started_at=run.started_at,
                    metrics={r.metric_name: r for r in res_list},
                )
            )

        return BenchmarkComparisonResult(
            eligible=True,
            reason=None,
            items=tuple(items),
        )
