"""
Canonical local embedding adapter registry for Step 62.
"""
from __future__ import annotations

from sovereign_backend.retrieval.embeddings.adapter_contract import EmbeddingAdapter
from sovereign_backend.retrieval.embeddings.local_sentence_embedding import (
    LocalSentenceEmbeddingAdapter,
    TestDeterministicEmbeddingAdapter,
)
from sovereign_backend.retrieval.embeddings.local_transformers import LocalTransformersEmbeddingAdapter


class EmbeddingAdapterRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, EmbeddingAdapter] = {
            "local-transformers-embedding": LocalTransformersEmbeddingAdapter(),
            "local-sentence-embedding": LocalSentenceEmbeddingAdapter(),
            "test-deterministic-embedding": TestDeterministicEmbeddingAdapter(),
        }

    def get(self, adapter_id: str) -> EmbeddingAdapter:
        if adapter_id not in self._adapters:
            raise KeyError(f"Unsupported embedding adapter '{adapter_id}'.")
        return self._adapters[adapter_id]

    def list_health(self) -> list[dict[str, object]]:
        return [a.health() for a in self._adapters.values()]
