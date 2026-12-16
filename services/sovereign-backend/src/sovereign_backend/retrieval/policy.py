"""
Local-only retrieval privacy and ownership policy guards for Step 62.
"""
from __future__ import annotations

from sovereign_backend.retrieval.models import (
    MAX_QUERY_LENGTH,
    MAX_SELECTED_COLLECTIONS,
    MAX_TOP_K,
    RETRIEVAL_MODES,
)


class RetrievalPolicyError(PermissionError):
    """Raised when a retrieval request violates ownership, privacy, or local-only policy."""


def validate_search_bounds(
    *,
    query: str,
    retrieval_mode: str,
    collection_ids: list[str],
    top_k: int,
    timeout_seconds: int,
) -> tuple[str, str, int, int]:
    clean_query = (query or "").strip()
    if not clean_query:
        raise ValueError("Search query must be non-empty.")
    if len(clean_query) > MAX_QUERY_LENGTH:
        raise ValueError(f"Search query exceeds maximum length ({MAX_QUERY_LENGTH} chars).")
    mode = (retrieval_mode or "hybrid").strip().lower()
    if mode not in RETRIEVAL_MODES:
        raise ValueError(f"Unsupported retrieval_mode '{mode}'.")
    if not collection_ids:
        raise RetrievalPolicyError("At least one authorized collection_id is required.")
    if len(collection_ids) > MAX_SELECTED_COLLECTIONS:
        raise ValueError(f"Cannot search more than {MAX_SELECTED_COLLECTIONS} collections at once.")
    k = max(1, min(int(top_k), MAX_TOP_K))
    tout = max(1, min(int(timeout_seconds), 30))
    return clean_query, mode, k, tout
