"""
Deterministic business data summary helper for Step 67 (no arbitrary SQL or audited claims).
"""
from __future__ import annotations

from typing import Any


def summarize_numeric_series(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "sum": 0.0, "average": 0.0}
    total = sum(values)
    return {
        "count": len(values),
        "sum": round(total, 4),
        "average": round(total / len(values), 4),
        "min": min(values),
        "max": max(values),
    }
