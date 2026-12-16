"""
RAG request and policy validation for Step 63.
"""
from __future__ import annotations

from sovereign_backend.rag.models import (
    MAX_DISTINCT_SOURCES,
    MAX_EVIDENCE_BLOCKS,
    MAX_RETRIEVED_CHUNKS,
    MAX_SELECTED_COLLECTIONS,
    MAX_SELECTED_SOURCES,
    RAG_MODES,
)


class RagPolicyError(PermissionError):
    """Raised when a RAG request violates mode, ownership, or external-transfer policy."""


def validate_rag_request_bounds(
    *,
    rag_mode: str,
    user_query: str,
    selected_collection_ids: list[str],
    selected_source_ids: list[str],
    top_k: int,
    maximum_sources: int,
    maximum_evidence_blocks: int,
    target_kind: str,
    allow_external_transfer: bool,
) -> tuple[str, str, int, int, int]:
    mode = (rag_mode or "manual").strip().lower()
    if mode not in RAG_MODES:
        raise ValueError(f"Unsupported rag_mode '{mode}'.")
    q = (user_query or "").strip()
    if not q:
        raise ValueError("user_query must be non-empty.")
    if len(selected_collection_ids) > MAX_SELECTED_COLLECTIONS:
        raise ValueError(f"Cannot select more than {MAX_SELECTED_COLLECTIONS} collections.")
    if len(selected_source_ids) > MAX_SELECTED_SOURCES:
        raise ValueError(f"Cannot select more than {MAX_SELECTED_SOURCES} sources.")
    if target_kind == "external" and mode != "automatic-with-approved-external":
        raise RagPolicyError("External target requires rag_mode='automatic-with-approved-external'.")
    if target_kind == "external" and not allow_external_transfer:
        raise RagPolicyError("External transfer is disabled unless explicitly requested and approved.")
    k = max(1, min(int(top_k), MAX_RETRIEVED_CHUNKS))
    max_src = max(1, min(int(maximum_sources), MAX_DISTINCT_SOURCES))
    max_ev = max(1, min(int(maximum_evidence_blocks), MAX_EVIDENCE_BLOCKS))
    return mode, q, k, max_src, max_ev
