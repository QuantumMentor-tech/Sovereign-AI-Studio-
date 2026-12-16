"""
Hybrid search fusion combiner for Step 62.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.retrieval.models import DEFAULT_RRF_K, HYBRID_FUSION_VERSION
from sovereign_backend.retrieval.search.fusion import reciprocal_rank_fusion
from sovereign_backend.retrieval.search.ranking import sort_ranked_entries


def combine_hybrid_rankings(
    *,
    keyword_hits: list[dict[str, Any]],
    vector_hits: list[dict[str, Any]],
    keyword_weight: float = 1.0,
    vector_weight: float = 1.0,
    fusion_constant: int = DEFAULT_RRF_K,
) -> list[dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for rank, hit in enumerate(keyword_hits, start=1):
        cid = hit["retrieval_chunk_id"]
        merged[cid] = {
            **hit,
            "keyword_rank": rank,
            "keyword_score": hit["keyword_score"],
            "vector_rank": hit.get("vector_rank"),
            "vector_score": hit.get("vector_score"),
        }
    for rank, hit in enumerate(vector_hits, start=1):
        cid = hit["retrieval_chunk_id"]
        if cid in merged:
            merged[cid]["vector_rank"] = rank
            merged[cid]["vector_score"] = hit["vector_score"]
        else:
            merged[cid] = {
                **hit,
                "keyword_rank": None,
                "keyword_score": None,
                "vector_rank": rank,
                "vector_score": hit["vector_score"],
            }

    for entry in merged.values():
        entry["hybrid_score"] = reciprocal_rank_fusion(
            keyword_rank=entry.get("keyword_rank"),
            vector_rank=entry.get("vector_rank"),
            keyword_weight=keyword_weight,
            vector_weight=vector_weight,
            fusion_constant=fusion_constant,
        )
        entry["fusion_algorithm"] = "reciprocal-rank-fusion"
        entry["fusion_version"] = HYBRID_FUSION_VERSION

    return sort_ranked_entries(list(merged.values()), "hybrid_score")
