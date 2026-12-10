"""
Static benchmark suite definitions and fixed local prompts — Step 37.
Prompts are stored in code, contain no user data, and are never editable by renderer.
"""
from __future__ import annotations

from sovereign_backend.benchmarking.models import (
    BENCHMARK_DEFINITION_VERSION,
    BenchmarkPromptSpec,
    BenchmarkSuiteDefinition,
    BenchmarkSuiteId,
)

__all__ = [
    "FIXED_BENCHMARK_PROMPTS",
    "STATIC_BENCHMARK_SUITES",
    "get_suite",
    "list_suites",
    "get_prompts_for_suite",
]

FIXED_BENCHMARK_PROMPTS: tuple[BenchmarkPromptSpec, ...] = (
    BenchmarkPromptSpec(
        prompt_id="short_completion",
        label="Short Completion",
        prompt_text="Continue this sequence with the next four integers: 2, 4, 6, 8,",
        validation_kind="text",
    ),
    BenchmarkPromptSpec(
        prompt_id="structured_output",
        label="Structured Output",
        prompt_text=(
            "Return a JSON object with the keys status and value. "
            "Set status to ready and value to 1."
        ),
        validation_kind="json",
    ),
    BenchmarkPromptSpec(
        prompt_id="repetition_stability",
        label="Repetition Stability",
        prompt_text="Write exactly ten short words describing a quiet library.",
        validation_kind="text",
    ),
)

STATIC_BENCHMARK_SUITES: dict[BenchmarkSuiteId, BenchmarkSuiteDefinition] = {
    "quick": BenchmarkSuiteDefinition(
        suite_id="quick",
        display_name="Quick Benchmark",
        description="Verify runtime viability and obtain approximate first-token and generation throughput.",
        definition_version=BENCHMARK_DEFINITION_VERSION,
        warmup_runs=1,
        measured_runs=1,
        max_new_tokens=32,
        max_total_duration_seconds=180,
        prompts=(FIXED_BENCHMARK_PROMPTS[0],),
    ),
    "standard": BenchmarkSuiteDefinition(
        suite_id="standard",
        display_name="Standard Benchmark",
        description="Produce a more stable local performance sample across fixed prompts.",
        definition_version=BENCHMARK_DEFINITION_VERSION,
        warmup_runs=1,
        measured_runs=3,
        max_new_tokens=64,
        max_total_duration_seconds=600,
        prompts=FIXED_BENCHMARK_PROMPTS,
    ),
    "extended": BenchmarkSuiteDefinition(
        suite_id="extended",
        display_name="Extended Benchmark",
        description="Evaluate sustained profile behavior under bounded multi-run load.",
        definition_version=BENCHMARK_DEFINITION_VERSION,
        warmup_runs=2,
        measured_runs=5,
        max_new_tokens=128,
        max_total_duration_seconds=1200,
        prompts=FIXED_BENCHMARK_PROMPTS,
    ),
}


def list_suites() -> tuple[BenchmarkSuiteDefinition, ...]:
    return (
        STATIC_BENCHMARK_SUITES["quick"],
        STATIC_BENCHMARK_SUITES["standard"],
        STATIC_BENCHMARK_SUITES["extended"],
    )


def get_suite(suite_id: str) -> BenchmarkSuiteDefinition:
    if suite_id not in STATIC_BENCHMARK_SUITES:
        raise ValueError(f"Unsupported benchmark suite: {suite_id}")
    return STATIC_BENCHMARK_SUITES[suite_id]  # type: ignore[index]


def get_prompts_for_suite(suite_id: str) -> list[BenchmarkPromptSpec]:
    suite = get_suite(suite_id)
    prompts = suite.prompts
    return [prompts[i % len(prompts)] for i in range(suite.measured_runs)]
