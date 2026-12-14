"""
Source freshness and metadata helpers for Step 55.
"""
from __future__ import annotations

from datetime import datetime, timezone


def compute_freshness_state(*, published_at: str | None, modified_at: str | None, retrieved_at: str) -> str:
    candidate = modified_at or published_at
    if not candidate:
        return "unknown"
    try:
        dt = datetime.fromisoformat(candidate.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        ref = datetime.fromisoformat(retrieved_at.replace("Z", "+00:00"))
        if ref.tzinfo is None:
            ref = ref.replace(tzinfo=timezone.utc)
        age_days = (ref - dt).days
        if age_days <= 90:
            return "current"
        if age_days <= 365:
            return "possibly-stale"
        return "stale"
    except ValueError:
        return "unknown"
