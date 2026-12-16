"""
Local Transformers embedding adapter for Step 62 (checks local torch/transformers availability;
never downloads models automatically).
"""
from __future__ import annotations

import importlib.util
from typing import Any

from sovereign_backend.retrieval.embeddings.models import EmbeddingBatchResult


class LocalTransformersEmbeddingAdapter:
    adapter_id = "local-transformers-embedding"
    adapter_version = "1.0.0"
    is_test_only = False

    def probe(self) -> dict[str, Any]:
        has_tf = importlib.util.find_spec("transformers") is not None
        has_torch = importlib.util.find_spec("torch") is not None
        return {
            "adapter_id": self.adapter_id,
            "available": has_tf and has_torch,
            "reason": "ready" if (has_tf and has_torch) else "transformers/torch not installed",
        }

    def validate_model(self, model_meta: dict[str, Any]) -> dict[str, Any]:
        p = self.probe()
        return {"valid": p["available"], "reason": p["reason"]}

    def prepare(self, profile: dict[str, Any]) -> None:
        if not self.probe()["available"]:
            raise RuntimeError("local-transformers-embedding runtime is unavailable.")

    def embed_documents(self, texts: list[str], profile: dict[str, Any]) -> EmbeddingBatchResult:
        raise RuntimeError("local-transformers-embedding requires a loaded local model artifact.")

    def embed_query(self, query: str, profile: dict[str, Any]) -> EmbeddingBatchResult:
        raise RuntimeError("local-transformers-embedding requires a loaded local model artifact.")

    def cancel(self) -> None:
        return None

    def dispose(self) -> None:
        return None

    def health(self) -> dict[str, Any]:
        return self.probe()
