"""
Deterministic result deduplication and source diversity for Step 62.
"""
from __future__ import annotations

from typing import Any


def deduplicate_ranked_candidates(
    candidates: list[dict[str, Any]],
    *,
    top_k: int,
    max_per_section: int = 2,
) -> list[dict[str, Any]]:
    seen_digests: set[str] = set()
    section_counts: dict[str, int] = {}
    out: list[dict[str, Any]] = []
    for cand in candidates:
        digest = cand.get("content_digest") or cand["retrieval_chunk_id"]
        if digest in seen_digests:
            continue
        sec_key = str(cand.get("section_id") or cand["retrieval_chunk_id"])
        if section_counts.get(sec_key, 0) >= max_per_section:
            continue
        seen_digests.add(digest)
        section_counts[sec_key] = section_counts.get(sec_key, 0) + 1
        out.append(cand)
        if len(out) >= top_k:
            break
    return out
