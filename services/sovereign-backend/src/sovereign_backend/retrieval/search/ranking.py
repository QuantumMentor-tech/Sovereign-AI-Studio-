"""
Deterministic tie-breaking and ranking helpers for Step 62.
"""
from __future__ import annotations

from typing import Any


def sort_ranked_entries(entries: list[dict[str, Any]], score_key: str) -> list[dict[str, Any]]:
    return sorted(
        entries,
        key=lambda e: (-float(e.get(score_key) or 0.0), str(e["retrieval_chunk_id"])),
    )
