"""
Deterministic source diversification for Step 63 evidence selection.
"""
from __future__ import annotations

from typing import Any


def diversify_evidence_candidates(
    candidates: list[dict[str, Any]],
    *,
    maximum_evidence_blocks: int,
    maximum_sources: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    selected: list[dict[str, Any]] = []
    overflow: list[dict[str, Any]] = []
    per_source_counts: dict[str, int] = {}
    distinct_sources: set[str] = set()
    max_per_source = max(1, maximum_evidence_blocks // max(1, min(maximum_sources, len({c["source_id"] for c in candidates}) or 1)))

    # First pass: take top item per distinct source up to maximum_sources
    for cand in candidates:
        sid = cand["source_id"]
        if sid not in distinct_sources and len(distinct_sources) < maximum_sources and len(selected) < maximum_evidence_blocks:
            distinct_sources.add(sid)
            per_source_counts[sid] = 1
            selected.append(cand)

    selected_ids = {c["retrieval_chunk_id"] for c in selected}
    # Second pass: fill remaining evidence budget respecting per-source cap
    for cand in candidates:
        cid = cand["retrieval_chunk_id"]
        if cid in selected_ids:
            continue
        sid = cand["source_id"]
        if len(selected) < maximum_evidence_blocks and sid in distinct_sources and per_source_counts.get(sid, 0) < max_per_source + 1:
            per_source_counts[sid] = per_source_counts.get(sid, 0) + 1
            selected.append(cand)
            selected_ids.add(cid)
        else:
            overflow.append({**cand, "exclusion_reason": "diversification_or_limit"})

    return selected, overflow
