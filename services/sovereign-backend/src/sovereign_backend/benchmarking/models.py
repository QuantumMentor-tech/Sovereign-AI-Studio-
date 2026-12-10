"""
Domain models and constants for Model Benchmarking and Resource Estimation — Step 37.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal, Optional

__all__ = [
    "BENCHMARK_DEFINITION_VERSION",
    "BENCHMARK_SUITES",
    "BENCHMARK_STATES",
    "TERMINAL_BENCHMARK_STATES",
    "BENCHMARK_PROGRESS_STAGES",
    "BENCHMARK_METRIC_NAMES",
    "METRIC_CONFIDENCES",
    "ESTIMATE_VERSION",
    "MAX_CONCURRENT_BENCHMARKS",
    "POLLING_INTERVAL_MS",
    "MAX_RETAINED_SAMPLES_PER_METRIC",
    "MAX_CALIBRATIONS_PER_PROFILE",
    "BenchmarkSuiteId",
    "BenchmarkRunState",
    "MetricConfidence",
    "BenchmarkPromptSpec",
    "BenchmarkSuiteDefinition",
    "StatisticalSummary",
    "BenchmarkMetricSample",
    "BenchmarkRunRecord",
    "BenchmarkResultRecord",
    "ResourceCalibrationRecord",
    "BenchmarkRecommendation",
    "BenchmarkComparisonItem",
    "BenchmarkComparisonResult",
    "ProfileBenchmarkSummary",
    "bucket_logical_cores",
    "bucket_total_memory_bytes",
]

BENCHMARK_DEFINITION_VERSION = "1.0"
ESTIMATE_VERSION = "1.0"
MAX_CONCURRENT_BENCHMARKS = 1
POLLING_INTERVAL_MS = 250
MAX_RETAINED_SAMPLES_PER_METRIC = 4800
MAX_CALIBRATIONS_PER_PROFILE = 5

BENCHMARK_SUITES: tuple[str, ...] = ("quick", "standard", "extended")

BENCHMARK_STATES: tuple[str, ...] = (
    "queued",
    "preparing",
    "warming-up",
    "running",
    "cancelling",
    "completed",
    "cancelled",
    "failed",
    "timed-out",
)

TERMINAL_BENCHMARK_STATES: frozenset[str] = frozenset({
    "completed",
    "cancelled",
    "failed",
    "timed-out",
})

BENCHMARK_PROGRESS_STAGES: tuple[str, ...] = (
    "validating",
    "preparing-runtime",
    "warming-up",
    "measuring",
    "observing-resources",
    "calculating-results",
    "saving-results",
    "completed",
)

BENCHMARK_METRIC_NAMES: tuple[str, ...] = (
    "runtime_prepare_ms",
    "cold_start_ms",
    "warm_start_ms",
    "time_to_first_token_ms",
    "prompt_token_count",
    "generated_token_count",
    "prompt_tokens_per_second",
    "generation_tokens_per_second",
    "total_generation_ms",
    "cancellation_response_ms",
    "peak_memory_bytes",
    "steady_memory_bytes",
    "accelerator_peak_memory_bytes",
    "output_limit_respected",
    "runtime_cleanup_ms",
)

METRIC_CONFIDENCES: tuple[str, ...] = (
    "measured",
    "runtime-reported",
    "estimated",
    "unavailable",
)

BenchmarkSuiteId = Literal["quick", "standard", "extended"]
BenchmarkRunState = Literal[
    "queued",
    "preparing",
    "warming-up",
    "running",
    "cancelling",
    "completed",
    "cancelled",
    "failed",
    "timed-out",
]
MetricConfidence = Literal["measured", "runtime-reported", "estimated", "unavailable"]


def bucket_logical_cores(count: int | None) -> str | None:
    """Bucket logical core count so no unique hardware fingerprint is stored."""
    if count is None or count <= 0:
        return None
    if count <= 4:
        return "1-4"
    if count <= 8:
        return "5-8"
    if count <= 16:
        return "9-16"
    if count <= 32:
        return "17-32"
    return "33+"


def bucket_total_memory_bytes(total_bytes: int | None) -> str | None:
    """Bucket total memory into coarse ranges to preserve hardware privacy."""
    if total_bytes is None or total_bytes <= 0:
        return None
    gib = total_bytes / (1024 ** 3)
    if gib < 8:
        return "less than 8 GiB"
    if gib < 16:
        return "8-15 GiB"
    if gib < 32:
        return "16-31 GiB"
    if gib < 64:
        return "32-63 GiB"
    return "64 GiB+"


@dataclass(frozen=True)
class BenchmarkPromptSpec:
    prompt_id: str
    label: str
    prompt_text: str
    validation_kind: Literal["text", "json"] = "text"


@dataclass(frozen=True)
class BenchmarkSuiteDefinition:
    suite_id: BenchmarkSuiteId
    display_name: str
    description: str
    definition_version: str
    warmup_runs: int
    measured_runs: int
    max_new_tokens: int
    max_total_duration_seconds: int
    prompts: tuple[BenchmarkPromptSpec, ...]


@dataclass(frozen=True)
class StatisticalSummary:
    sample_count: int
    minimum_value: Optional[float] = None
    maximum_value: Optional[float] = None
    mean_value: Optional[float] = None
    median_value: Optional[float] = None
    standard_deviation: Optional[float] = None


@dataclass(frozen=True)
class BenchmarkMetricSample:
    metric_name: str
    metric_value: Optional[float]
    metric_unit: str
    confidence: MetricConfidence
    values: tuple[float, ...] = ()
    warning_codes: tuple[str, ...] = ()


@dataclass(frozen=True)
class BenchmarkRunRecord:
    benchmark_run_id: str
    model_id: str
    model_variant_id: Optional[str]
    model_profile_id: str
    runtime_adapter_id: str
    benchmark_suite: BenchmarkSuiteId
    benchmark_definition_version: str
    state: BenchmarkRunState
    profile_revision: int
    model_metadata_revision: Optional[int]
    resource_tier: Optional[str]
    logical_core_bucket: Optional[str]
    memory_bucket: Optional[str]
    compute_backend_hint: Optional[str]
    runtime_version: Optional[str]
    application_version: Optional[str]
    database_schema_version: Optional[int]
    started_at: str
    completed_at: Optional[str]
    failure_code: Optional[str]
    revision: int


@dataclass(frozen=True)
class BenchmarkResultRecord:
    benchmark_result_id: str
    benchmark_run_id: str
    metric_name: str
    metric_value: Optional[float]
    metric_unit: str
    confidence: MetricConfidence
    sample_count: int
    minimum_value: Optional[float]
    maximum_value: Optional[float]
    mean_value: Optional[float]
    median_value: Optional[float]
    standard_deviation: Optional[float]
    warning_codes: tuple[str, ...]
    created_at: str


@dataclass(frozen=True)
class ResourceCalibrationRecord:
    calibration_id: str
    model_profile_id: str
    profile_revision: int
    benchmark_run_id: str
    estimate_version: str
    predicted_peak_memory_bytes: Optional[int]
    observed_peak_memory_bytes: Optional[int]
    calibrated_minimum_bytes: Optional[int]
    calibrated_recommended_bytes: Optional[int]
    calibration_ratio: Optional[float]
    confidence: str
    sample_count: int
    created_at: str
    expires_at: str


@dataclass(frozen=True)
class BenchmarkRecommendation:
    code: str
    title: str
    explanation: str
    severity: Literal["info", "advisory", "warning"] = "advisory"


@dataclass(frozen=True)
class BenchmarkComparisonItem:
    benchmark_run_id: str
    model_id: str
    model_profile_id: str
    runtime_adapter_id: str
    benchmark_suite: BenchmarkSuiteId
    benchmark_definition_version: str
    started_at: str
    metrics: dict[str, BenchmarkResultRecord] = field(default_factory=dict)


@dataclass(frozen=True)
class BenchmarkComparisonResult:
    eligible: bool
    reason: Optional[str]
    items: tuple[BenchmarkComparisonItem, ...] = ()


@dataclass(frozen=True)
class ProfileBenchmarkSummary:
    model_profile_id: str
    total_runs: int
    completed_runs: int
    latest_run: Optional[BenchmarkRunRecord]
    latest_results: tuple[BenchmarkResultRecord, ...]
    latest_calibration: Optional[ResourceCalibrationRecord]
    recommendations: tuple[BenchmarkRecommendation, ...]
