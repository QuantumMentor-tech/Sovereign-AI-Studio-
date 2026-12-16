"""
Embedding models and response contracts for Step 62 (local-only).
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class EmbeddingBatchResult:
    embedding_model_id: str
    embedding_profile_id: str
    vector_dimension: int
    vector_dtype: str
    normalized: bool
    vectors: list[list[float]]
    input_count: int
    token_counts: list[int]
    duration_ms: float
    warnings: list[str] = field(default_factory=list)
