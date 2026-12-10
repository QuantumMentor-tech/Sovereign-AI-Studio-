"""
Explainable, advisory benchmark recommendations — Step 37.
Never mutates profiles, never claims quality improvement, never ranks models universally.
"""
from __future__ import annotations
from typing import Iterable, Optional

from sovereign_backend.benchmarking.models import (
    BenchmarkRecommendation,
    BenchmarkResultRecord,
)

__all__ = ["generate_benchmark_recommendations"]


def generate_benchmark_recommendations(
    *,
    context_size: int,
    batch_size: int,
    gpu_offload_layers: int,
    execution_timeout_seconds: int,
    results: Iterable[BenchmarkResultRecord],
    available_memory_bytes: Optional[int] = None,
) -> tuple[BenchmarkRecommendation, ...]:
    """Generate deterministic, explainable guidance from observed benchmark metrics."""
    by_name = {r.metric_name: r for r in results}
    recs: list[BenchmarkRecommendation] = []

    peak_mem = by_name.get("peak_memory_bytes")
    if peak_mem is None or peak_mem.metric_value is None or peak_mem.confidence == "unavailable":
        recs.append(BenchmarkRecommendation(
            code="resource-measurement-unavailable",
            title="Resource measurement unavailable",
            explanation=(
                "Process memory could not be observed during this run; "
                "memory estimates remain uncalibrated."
            ),
            severity="info",
        ))
    elif available_memory_bytes is not None and available_memory_bytes > 0:
        if peak_mem.metric_value > available_memory_bytes * 0.85:
            if context_size > 2048:
                recs.append(BenchmarkRecommendation(
                    code="reduce-context-size",
                    title="Consider reducing context size",
                    explanation=(
                        "Observed peak memory approached available system memory; "
                        "lowering context size reduces KV-cache memory pressure."
                    ),
                    severity="warning",
                ))
            if batch_size > 256:
                recs.append(BenchmarkRecommendation(
                    code="reduce-batch-size",
                    title="Consider reducing batch size",
                    explanation=(
                        "Observed peak memory was high relative to available memory; "
                        "a smaller batch size lowers scratch buffer usage."
                    ),
                    severity="advisory",
                ))
            if gpu_offload_layers > 0:
                recs.append(BenchmarkRecommendation(
                    code="reduce-gpu-offload",
                    title="Consider reducing GPU offload layers",
                    explanation=(
                        "Memory pressure was elevated; offloading fewer layers can improve stability."
                    ),
                    severity="advisory",
                ))
            recs.append(BenchmarkRecommendation(
                code="use-smaller-variant",
                title="Consider a smaller quantized variant",
                explanation=(
                    "If memory headroom remains tight, selecting a smaller local variant "
                    "reduces baseline memory requirements."
                ),
                severity="advisory",
            ))

    total_ms = by_name.get("total_generation_ms")
    if (
        total_ms is not None
        and total_ms.metric_value is not None
        and execution_timeout_seconds > 0
        and total_ms.metric_value > (execution_timeout_seconds * 1000 * 0.75)
    ):
        recs.append(BenchmarkRecommendation(
            code="increase-timeout",
            title="Consider increasing execution timeout",
            explanation=(
                "Observed generation duration exceeded 75% of the configured profile timeout."
            ),
            severity="warning",
        ))

    if not recs or (len(recs) == 1 and recs[0].code == "resource-measurement-unavailable"):
        recs.append(BenchmarkRecommendation(
            code="profile-stable",
            title="Current profile appears stable",
            explanation=(
                "Observed runtime metrics stayed within configured profile limits."
            ),
            severity="info",
        ))

    return tuple(recs)
