"""
Statistical summary helper using Python standard-library statistics — Step 37.
"""
from __future__ import annotations
import statistics

from sovereign_backend.benchmarking.models import StatisticalSummary

__all__ = ["compute_metric_summary"]


def compute_metric_summary(values: list[float] | tuple[float, ...]) -> StatisticalSummary:
    """
    Compute min, max, mean, median, and sample standard deviation.
    Does not compute misleading percentiles on small samples or hide outliers.
    """
    clean = [float(v) for v in values]
    count = len(clean)
    if count == 0:
        return StatisticalSummary(sample_count=0)

    minimum = min(clean)
    maximum = max(clean)
    mean_val = statistics.mean(clean)
    median_val = statistics.median(clean)
    stdev_val = statistics.stdev(clean) if count >= 2 else None

    return StatisticalSummary(
        sample_count=count,
        minimum_value=round(minimum, 4),
        maximum_value=round(maximum, 4),
        mean_value=round(mean_val, 4),
        median_value=round(median_val, 4),
        standard_deviation=round(stdev_val, 4) if stdev_val is not None else None,
    )
