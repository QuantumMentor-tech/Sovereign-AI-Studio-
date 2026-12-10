"""
Core benchmarking unit tests — Step 37.
Covers static suites, fixed prompts, statistics, output validation,
resource observers (Windows/Linux/macOS/accelerator + cleanup),
calibration, recommendations, comparison eligibility, and hardware privacy.
"""
from __future__ import annotations
import time
import pytest

from sovereign_backend.benchmarking.calibration import compute_calibration
from sovereign_backend.benchmarking.models import (
    BENCHMARK_DEFINITION_VERSION,
    BenchmarkResultRecord,
    bucket_logical_cores,
    bucket_total_memory_bytes,
)
from sovereign_backend.benchmarking.output_validation import validate_benchmark_output
from sovereign_backend.benchmarking.recommendations import generate_benchmark_recommendations
from sovereign_backend.benchmarking.repository import BenchmarkRepository
from sovereign_backend.benchmarking.resource_observers.accelerator import observe_accelerator_memory_bytes
from sovereign_backend.benchmarking.resource_observers.base import (
    BaseResourceObserver,
    BoundedResourceSampler,
    ProcessMemorySample,
)
from sovereign_backend.benchmarking.resource_observers.linux import (
    parse_proc_statm_rss_bytes,
    parse_proc_status_rss_bytes,
)
from sovereign_backend.benchmarking.resource_observers.macos import parse_ps_rss_output
from sovereign_backend.benchmarking.service import BenchmarkService
from sovereign_backend.benchmarking.statistics import compute_metric_summary
from sovereign_backend.benchmarking.suites import (
    FIXED_BENCHMARK_PROMPTS,
    get_prompts_for_suite,
    get_suite,
    list_suites,
)
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager


def test_static_suites_and_limits():
    suites = list_suites()
    assert [s.suite_id for s in suites] == ["quick", "standard", "extended"]

    q = get_suite("quick")
    assert (q.warmup_runs, q.measured_runs, q.max_new_tokens, q.max_total_duration_seconds) == (1, 1, 32, 180)

    s = get_suite("standard")
    assert (s.warmup_runs, s.measured_runs, s.max_new_tokens, s.max_total_duration_seconds) == (1, 3, 64, 600)

    e = get_suite("extended")
    assert (e.warmup_runs, e.measured_runs, e.max_new_tokens, e.max_total_duration_seconds) == (2, 5, 128, 1200)

    assert len(get_prompts_for_suite("extended")) == 5
    assert len(FIXED_BENCHMARK_PROMPTS) == 3
    with pytest.raises(ValueError):
        get_suite("unlimited")


def test_statistical_summary():
    empty = compute_metric_summary([])
    assert empty.sample_count == 0
    assert empty.mean_value is None

    single = compute_metric_summary([12.5])
    assert single.sample_count == 1
    assert single.mean_value == 12.5
    assert single.standard_deviation is None

    multi = compute_metric_summary([10.0, 20.0, 30.0])
    assert multi.sample_count == 3
    assert multi.minimum_value == 10.0
    assert multi.maximum_value == 30.0
    assert multi.mean_value == 20.0
    assert multi.median_value == 20.0
    assert multi.standard_deviation == 10.0


def test_output_validation_structural_only():
    res_ok = validate_benchmark_output(
        '{"status": "ready", "value": 1}',
        validation_kind="json",
        max_new_tokens=32,
        reported_generated_tokens=10,
    )
    assert res_ok.valid is True
    assert res_ok.output_limit_respected is True
    assert res_ok.warnings == ()

    res_bad_json = validate_benchmark_output(
        "not json",
        validation_kind="json",
        max_new_tokens=32,
        reported_generated_tokens=10,
    )
    assert "structured-json-unparseable" in res_bad_json.warnings

    res_over = validate_benchmark_output(
        "hello world",
        validation_kind="text",
        max_new_tokens=5,
        reported_generated_tokens=10,
    )
    assert res_over.output_limit_respected is False
    assert "output-limit-exceeded" in res_over.warnings


def test_hardware_privacy_buckets():
    assert bucket_logical_cores(4) == "1-4"
    assert bucket_logical_cores(8) == "5-8"
    assert bucket_logical_cores(16) == "9-16"
    assert bucket_logical_cores(32) == "17-32"
    assert bucket_logical_cores(64) == "33+"
    assert bucket_total_memory_bytes(4 * 1024**3) == "less than 8 GiB"
    assert bucket_total_memory_bytes(16 * 1024**3) == "16-31 GiB"
    assert bucket_total_memory_bytes(64 * 1024**3) == "64 GiB+"


def test_resource_observer_parsers_and_cleanup():
    assert parse_proc_status_rss_bytes("Name:\tpython\nVmRSS:\t  1024 kB\n") == 1024 * 1024
    assert parse_proc_statm_rss_bytes("100 50 10 0 0 0 0", page_size=4096) == 50 * 4096
    assert parse_ps_rss_output("  2048 \n") == 2048 * 1024

    accel_bytes, accel_conf, _ = observe_accelerator_memory_bytes(1048576)
    assert accel_bytes == 1048576
    assert accel_conf == "runtime-reported"

    class _FakeObserver(BaseResourceObserver):
        def __init__(self):
            self.calls = 0

        def sample_process_memory(self, owned_pid=None):
            self.calls += 1
            return ProcessMemorySample(rss_bytes=100_000_000 + self.calls * 1000, confidence="measured")

    sampler = BoundedResourceSampler(_FakeObserver(), polling_interval_ms=50)
    sampler.start()
    time.sleep(0.15)
    assert sampler.is_active() is True
    summary = sampler.stop()
    assert sampler.is_active() is False
    assert summary.sample_count >= 1
    assert summary.peak_memory_bytes is not None
    assert summary.memory_confidence == "measured"


@pytest.mark.asyncio
async def test_calibration_cap_and_comparison_eligibility(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    repo = BenchmarkRepository(mgr._config.db_path)
    svc = BenchmarkService(mgr._config.db_path)

    # Unknown observed memory produces no calibration
    assert (
        compute_calibration(
            model_profile_id="prof-1",
            profile_revision=1,
            benchmark_run_id="run-0",
            predicted_peak_memory_bytes=1000,
            observed_peak_memory_bytes=None,
            sample_count=3,
        )
        is None
    )

    # Save 6 calibrations -> capped at 5
    for i in range(6):
        cal = compute_calibration(
            model_profile_id="prof-1",
            profile_revision=1,
            benchmark_run_id=f"run-{i}",
            predicted_peak_memory_bytes=100_000_000,
            observed_peak_memory_bytes=120_000_000 + i * 1000,
            sample_count=4,
        )
        assert cal is not None
        repo.save_calibration(cal)

    cals = repo.list_calibrations("prof-1")
    assert len(cals) == 5

    # Create two comparable completed runs
    r1 = repo.create_run(
        model_id="m1",
        model_variant_id=None,
        model_profile_id="p1",
        runtime_adapter_id="llama.cpp",
        benchmark_suite="quick",
        benchmark_definition_version=BENCHMARK_DEFINITION_VERSION,
        state="completed",
        profile_revision=1,
    )
    r2 = repo.create_run(
        model_id="m1",
        model_variant_id=None,
        model_profile_id="p2",
        runtime_adapter_id="llama.cpp",
        benchmark_suite="quick",
        benchmark_definition_version=BENCHMARK_DEFINITION_VERSION,
        state="completed",
        profile_revision=1,
    )
    r3_diff_adapter = repo.create_run(
        model_id="m1",
        model_variant_id=None,
        model_profile_id="p3",
        runtime_adapter_id="transformers",
        benchmark_suite="quick",
        benchmark_definition_version=BENCHMARK_DEFINITION_VERSION,
        state="completed",
        profile_revision=1,
    )
    for r in (r1, r2, r3_diff_adapter):
        repo.save_results(r.benchmark_run_id, [
            BenchmarkResultRecord(
                benchmark_result_id=f"res-{r.benchmark_run_id}",
                benchmark_run_id=r.benchmark_run_id,
                metric_name="time_to_first_token_ms",
                metric_value=50.0,
                metric_unit="ms",
                confidence="measured",
                sample_count=1,
                minimum_value=50.0,
                maximum_value=50.0,
                mean_value=50.0,
                median_value=50.0,
                standard_deviation=None,
                warning_codes=(),
                created_at="2026-01-01T00:00:00Z",
            )
        ])

    comp_ok = svc.compare_runs([r1.benchmark_run_id, r2.benchmark_run_id])
    assert comp_ok.eligible is True
    assert len(comp_ok.items) == 2

    comp_bad = svc.compare_runs([r1.benchmark_run_id, r3_diff_adapter.benchmark_run_id])
    assert comp_bad.eligible is False

    recs = generate_benchmark_recommendations(
        context_size=4096,
        batch_size=512,
        gpu_offload_layers=16,
        execution_timeout_seconds=60,
        results=[],
    )
    assert any(rc.code == "resource-measurement-unavailable" for rc in recs)
