"""
Step 62: Local Embedding subpackage.
"""
from sovereign_backend.retrieval.embeddings.adapter_registry import EmbeddingAdapterRegistry
from sovereign_backend.retrieval.embeddings.vector_validation import (
    VectorValidationError,
    deserialize_float32_vector,
    serialize_float32_vector,
    validate_and_normalize_vector,
)

__all__ = [
    "EmbeddingAdapterRegistry",
    "VectorValidationError",
    "deserialize_float32_vector",
    "serialize_float32_vector",
    "validate_and_normalize_vector",
]
