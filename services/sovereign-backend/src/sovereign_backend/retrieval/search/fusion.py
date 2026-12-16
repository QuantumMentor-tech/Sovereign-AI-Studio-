"""
Deterministic Reciprocal Rank Fusion (RRF) for Step 62 hybrid search.
"""
from __future__ import annotations

from sovereign_backend.retrieval.models import DEFAULT_RRF_K


def reciprocal_rank_fusion(
    *,
    keyword_rank: int | None,
    vector_rank: int | None,
    keyword_weight: float = 1.0,
    vector_weight: float = 1.0,
    fusion_constant: int = DEFAULT_RRF_K,
) -> float:
    score = 0.0
    if keyword_rank is not None and keyword_rank >= 1:
        score += keyword_weight / (fusion_constant + keyword_rank)
    if vector_rank is not None and vector_rank >= 1:
        score += vector_weight / (fusion_constant + vector_rank)
    return score
