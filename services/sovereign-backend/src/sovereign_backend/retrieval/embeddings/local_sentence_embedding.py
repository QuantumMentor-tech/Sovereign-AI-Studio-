"""
Local sentence-embedding and deterministic test-embedding adapters for Step 62.
"""
from __future__ import annotations

import hashlib
import importlib.util
import time
from typing import Any

from sovereign_backend.retrieval.embeddings.models import EmbeddingBatchResult
from sovereign_backend.retrieval.embeddings.vector_validation import validate_and_normalize_vector


class LocalSentenceEmbeddingAdapter:
    adapter_id = "local-sentence-embedding"
    adapter_version = "1.0.0"
    is_test_only = False

    def probe(self) -> dict[str, Any]:
        avail = importlib.util.find_spec("sentence_transformers") is not None
        return {
            "adapter_id": self.adapter_id,
            "available": avail,
            "reason": "ready" if avail else "sentence_transformers not installed",
        }

    def validate_model(self, model_meta: dict[str, Any]) -> dict[str, Any]:
        p = self.probe()
        return {"valid": p["available"], "reason": p["reason"]}

    def prepare(self, profile: dict[str, Any]) -> None:
        if not self.probe()["available"]:
            raise RuntimeError("local-sentence-embedding runtime is unavailable.")

    def embed_documents(self, texts: list[str], profile: dict[str, Any]) -> EmbeddingBatchResult:
        raise RuntimeError("local-sentence-embedding requires a loaded local model artifact.")

    def embed_query(self, query: str, profile: dict[str, Any]) -> EmbeddingBatchResult:
        raise RuntimeError("local-sentence-embedding requires a loaded local model artifact.")

    def cancel(self) -> None:
        return None

    def dispose(self) -> None:
        return None

    def health(self) -> dict[str, Any]:
        return self.probe()


class TestDeterministicEmbeddingAdapter:
    """
    Deterministic hashed-bag-of-tokens embedding adapter for tests ONLY.
    Never recommended for production semantic quality.
    """
    adapter_id = "test-deterministic-embedding"
    adapter_version = "1.0.0"
    is_test_only = True

    def probe(self) -> dict[str, Any]:
        return {"adapter_id": self.adapter_id, "available": True, "is_test_only": True, "reason": "test-only"}

    def validate_model(self, model_meta: dict[str, Any]) -> dict[str, Any]:
        return {"valid": True, "is_test_only": True, "reason": "deterministic test adapter"}

    def prepare(self, profile: dict[str, Any]) -> None:
        return None

    def _encode_one(self, text: str, dim: int, normalize: bool) -> list[float]:
        vec = [0.0] * dim
        tokens = [t.strip(".,!?;:\"'()[]{}").lower() for t in (text or "").split()]
        tokens = [t for t in tokens if t]
        if not tokens:
            vec[0] = 1.0
        else:
            for tok in tokens:
                digest = hashlib.sha256(tok.encode("utf-8")).digest()
                idx = int.from_bytes(digest[:4], "little") % dim
                sign = 1.0 if (digest[4] % 2 == 0) else -1.0
                vec[idx] += sign
            if all(v == 0.0 for v in vec):
                vec[0] = 1.0
        return validate_and_normalize_vector(vec, expected_dim=dim, normalize=normalize)

    def embed_documents(self, texts: list[str], profile: dict[str, Any]) -> EmbeddingBatchResult:
        t0 = time.perf_counter()
        dim = int(profile["vector_dimension"])
        norm = bool(profile.get("normalize_vectors", True))
        vectors = [self._encode_one(t, dim, norm) for t in texts]
        counts = [max(1, len((t or "").split())) for t in texts]
        return EmbeddingBatchResult(
            embedding_model_id=profile["embedding_model_id"],
            embedding_profile_id=profile["embedding_profile_id"],
            vector_dimension=dim,
            vector_dtype="float32",
            normalized=norm,
            vectors=vectors,
            input_count=len(texts),
            token_counts=counts,
            duration_ms=(time.perf_counter() - t0) * 1000.0,
        )

    def embed_query(self, query: str, profile: dict[str, Any]) -> EmbeddingBatchResult:
        return self.embed_documents([query], profile)

    def cancel(self) -> None:
        return None

    def dispose(self) -> None:
        return None

    def health(self) -> dict[str, Any]:
        return self.probe()
