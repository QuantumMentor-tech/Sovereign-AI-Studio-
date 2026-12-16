"""
Transparent search-result explanations for Step 62.
"""
from __future__ import annotations

from typing import Any


def build_result_explanation(
    *,
    retrieval_mode: str,
    source_title: str,
    source_revision_id: str,
    locator: dict[str, Any],
    keyword_rank: int | None = None,
    vector_rank: int | None = None,
    final_rank: int,
    matched_terms: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "retrieval_mode": retrieval_mode,
        "keyword_rank": keyword_rank,
        "vector_rank": vector_rank,
        "combined_rank": final_rank,
        "matched_source": source_title,
        "source_revision_id": source_revision_id,
        "chunk_locator": locator,
        "matched_terms": matched_terms or [],
    }
