"""
Local-only performance metrics and statistical aggregation for Step 50.
"""
from __future__ import annotations

import statistics
from datetime import datetime, timedelta, timezone
from typing import Any

from sovereign_backend.observability.context import new_uuid4
from sovereign_backend.observability.models import (
    METRIC_CONFIDENCES,
    PerformanceMetricRecord,
    utc_now_iso,
)
from sovereign_backend.observability.repository import ObservabilityRepository


class PerformanceMetricsService:
    def __init__(self, repo: ObservabilityRepository) -> None:
        self._repo = repo

    def record(
        self,
        *,
        metric_name: str,
        metric_value: float | None,
        metric_unit: str = "ms",
        confidence: str = "measured",
        trace_id: str | None = None,
        span_id: str | None = None,
        retention_days: int = 30,
    ) -> PerformanceMetricRecord:
        if confidence not in METRIC_CONFIDENCES:
            raise ValueError(f"Invalid metric confidence '{confidence}'.")
        now = datetime.now(timezone.utc)
        expires = now + timedelta(days=retention_days)
        rec = PerformanceMetricRecord(
            performance_metric_id=new_uuid4(),
            trace_id=trace_id,
            span_id=span_id,
            metric_name=metric_name,
            metric_value=metric_value,
            metric_unit=metric_unit,
            confidence=confidence,
            recorded_at=now.isoformat(),
            expires_at=expires.isoformat(),
        )
        self._repo.record_metric(rec)
        return rec

    def summarize(self, *, metric_name: str | None = None) -> dict[str, Any]:
        rows = self._repo.list_metrics(metric_name=metric_name, limit=500)
        grouped: dict[str, list[float]] = {}
        unknown_counts: dict[str, int] = {}
        for r in rows:
            if r.metric_value is None:
                unknown_counts[r.metric_name] = unknown_counts.get(r.metric_name, 0) + 1
            else:
                grouped.setdefault(r.metric_name, []).append(float(r.metric_value))

        summaries: dict[str, Any] = {}
        for name, vals in grouped.items():
            summaries[name] = {
                "count": len(vals),
                "minimum": min(vals),
                "maximum": max(vals),
                "mean": statistics.mean(vals),
                "median": statistics.median(vals),
                "standard_deviation": statistics.stdev(vals) if len(vals) > 1 else 0.0,
                "unknown_count": unknown_counts.get(name, 0),
            }
        return {"metrics": summaries, "total_samples": len(rows)}
