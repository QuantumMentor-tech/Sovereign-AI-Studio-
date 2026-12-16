"""
Local embedding model validation and smoke-test helpers for Step 62.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.retrieval.embeddings.adapter_registry import EmbeddingAdapterRegistry
from sovereign_backend.retrieval.embeddings.vector_validation import validate_and_normalize_vector


def validate_embedding_model_record(
    model: dict[str, Any],
    registry: EmbeddingAdapterRegistry,
) -> dict[str, Any]:
    adapter = registry.get(model["adapter_id"])
    res = adapter.validate_model(model)
    if not res.get("valid"):
        return {"valid": False, "reason": res.get("reason", "adapter validation failed")}

    # If test adapter is used, run a deterministic smoke test
    if adapter.is_test_only:
        smoke_profile = {
            "embedding_model_id": model["embedding_model_id"],
            "embedding_profile_id": "smoke",
            "vector_dimension": model["vector_dimension"],
            "normalize_vectors": True,
        }
        out = adapter.embed_query("smoke test", smoke_profile)
        validate_and_normalize_vector(out.vectors[0], expected_dim=model["vector_dimension"], normalize=True)

    return {"valid": True, "reason": res.get("reason", "ok"), "is_test_only": adapter.is_test_only}
