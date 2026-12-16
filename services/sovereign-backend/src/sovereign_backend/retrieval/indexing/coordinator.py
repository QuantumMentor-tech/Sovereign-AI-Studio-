"""
Indexing coordinator for Step 62: chunking -> keyword FTS5 -> local embedding -> vector storage -> verify.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.retrieval.chunking import build_chunks_for_revision
from sovereign_backend.retrieval.embeddings.adapter_registry import EmbeddingAdapterRegistry
from sovereign_backend.retrieval.embeddings.batching import iter_batches
from sovereign_backend.retrieval.embeddings.vector_validation import (
    serialize_float32_vector,
    validate_and_normalize_vector,
)
from sovereign_backend.retrieval.indexing.cancellation import IndexCancelledError


def build_generation_artifacts(
    *,
    collection: dict[str, Any],
    sources_with_content: list[dict[str, Any]],
    chunking_profile: dict[str, Any],
    embedding_profile: dict[str, Any] | None,
    adapter_registry: EmbeddingAdapterRegistry,
    generation_id: str,
    created_at: str,
    cancel_check: Any = None,
) -> dict[str, Any]:
    if cancel_check and cancel_check():
        raise IndexCancelledError("Cancelled before chunking.")

    all_chunks: list[dict[str, Any]] = []
    source_titles: dict[str, str] = {}
    for entry in sources_with_content:
        src = entry["source"]
        rev = entry["revision"]
        doc = entry["document"]
        source_titles[src["source_id"]] = src["safe_name"]
        chunks = build_chunks_for_revision(
            collection_id=collection["knowledge_collection_id"],
            project_id=collection.get("project_id"),
            workspace_id=collection.get("workspace_id"),
            source_id=src["source_id"],
            source_revision_id=rev["source_revision_id"],
            normalized_document_id=doc["normalized_document_id"],
            sections=entry["sections"],
            tables=entry["tables"],
            profile=chunking_profile,
            generation_id=generation_id,
            created_at=created_at,
        )
        all_chunks.extend(chunks)

    if cancel_check and cancel_check():
        raise IndexCancelledError("Cancelled before embedding.")

    vectors_payload: list[dict[str, Any]] = []
    if embedding_profile is not None and all_chunks:
        adapter = adapter_registry.get(embedding_profile["adapter_id"])
        adapter.prepare(embedding_profile)
        batch_size = int(embedding_profile.get("batch_size", 16))
        dim = int(embedding_profile["vector_dimension"])
        norm = bool(embedding_profile.get("normalize_vectors", True))
        for batch in iter_batches(all_chunks, batch_size):
            if cancel_check and cancel_check():
                adapter.cancel()
                raise IndexCancelledError("Cancelled during embedding.")
            texts = [c["normalized_text"] for c in batch]
            res = adapter.embed_documents(texts, embedding_profile)
            for chunk, raw_vec in zip(batch, res.vectors):
                norm_vec = validate_and_normalize_vector(raw_vec, expected_dim=dim, normalize=norm)
                blob, checksum = serialize_float32_vector(norm_vec)
                vectors_payload.append({
                    "retrieval_chunk_id": chunk["retrieval_chunk_id"],
                    "knowledge_collection_id": chunk["knowledge_collection_id"],
                    "source_id": chunk["source_id"],
                    "source_revision_id": chunk["source_revision_id"],
                    "embedding_profile_id": embedding_profile["embedding_profile_id"],
                    "generation_id": generation_id,
                    "vector_dimension": dim,
                    "vector_dtype": "float32",
                    "normalized": norm,
                    "vector_blob": blob,
                    "vector_checksum": checksum,
                })

    return {
        "chunks": all_chunks,
        "source_titles": source_titles,
        "vectors": vectors_payload,
    }
