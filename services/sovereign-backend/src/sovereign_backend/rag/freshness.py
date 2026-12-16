"""
Source freshness classification for Step 63.
"""
from __future__ import annotations

from typing import Any


def evaluate_source_freshness(
    *,
    staleness_state: str | None,
    source_status: str | None,
) -> str:
    if source_status != "ingested":
        return "stale"
    if staleness_state == "stale":
        return "stale"
    if staleness_state == "possibly-stale":
        return "possibly-stale"
    if staleness_state == "current":
        return "current"
    return "unknown"


def has_freshness_warnings(evidence_blocks: list[dict[str, Any]]) -> bool:
    return any(ev.get("freshness_state") in {"possibly-stale", "stale"} for ev in evidence_blocks)
