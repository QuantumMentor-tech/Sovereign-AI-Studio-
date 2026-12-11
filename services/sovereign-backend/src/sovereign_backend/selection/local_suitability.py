"""
Optional bounded local suitability evaluator (Step 47).
Advisory only; never executes externally or selects policy-blocked candidates.
"""
from __future__ import annotations

from typing import Callable


def evaluate_local_suitability_advisory(
    *,
    candidate_ids: list[str],
    has_secret_findings: bool,
    local_suitability_fn: Callable[[list[str]], dict[str, object] | None] | None = None,
) -> dict[str, object] | None:
    if local_suitability_fn is None or has_secret_findings or not candidate_ids:
        return None
    raw = local_suitability_fn(candidate_ids)
    if not isinstance(raw, dict):
        return None
    cid = str(raw.get("candidate_id", ""))
    if cid not in candidate_ids:
        return None
    return {
        "candidate_id": cid,
        "suitability": str(raw.get("suitability", "advisory")),
        "confidence": str(raw.get("confidence", "low")),
        "safe_reasons": [str(r) for r in (raw.get("safe_reasons") or [])][:5],  # type: ignore[union-attr]
    }
