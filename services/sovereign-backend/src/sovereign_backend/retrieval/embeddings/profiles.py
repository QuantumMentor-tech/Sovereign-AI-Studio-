"""
Embedding profile validation for Step 62.
"""
from __future__ import annotations

from sovereign_backend.retrieval.models import POOLING_STRATEGIES


def validate_embedding_profile_params(
    *,
    pooling_strategy: str,
    vector_dtype: str,
    vector_dimension: int,
    maximum_input_tokens: int,
    batch_size: int,
) -> None:
    if pooling_strategy not in POOLING_STRATEGIES:
        raise ValueError(f"Unsupported pooling_strategy '{pooling_strategy}'.")
    if vector_dtype != "float32":
        raise ValueError("Only 'float32' vector_dtype is approved in Step 62.")
    if vector_dimension <= 0 or vector_dimension > 8192:
        raise ValueError("vector_dimension must be between 1 and 8192.")
    if maximum_input_tokens <= 0 or maximum_input_tokens > 32768:
        raise ValueError("maximum_input_tokens must be between 1 and 32768.")
    if batch_size <= 0 or batch_size > 256:
        raise ValueError("batch_size must be between 1 and 256.")
