"""
Stale-index detection for Step 62.
"""
from __future__ import annotations

from typing import Any


def check_index_staleness(
    *,
    index_state: dict[str, Any],
    active_sources: list[dict[str, Any]],
    indexed_revision_ids: set[str],
    requested_chunking_profile_id: str | None = None,
    requested_embedding_profile_id: str | None = None,
) -> tuple[bool, str | None]:
    if not index_state.get("active_generation_id"):
        return False, None
    if requested_chunking_profile_id and index_state.get("chunking_profile_id") != requested_chunking_profile_id:
        return True, "Chunking profile changed."
    if requested_embedding_profile_id and index_state.get("embedding_profile_id") and index_state.get("embedding_profile_id") != requested_embedding_profile_id:
        return True, "Embedding profile changed; vector rebuild required."
    active_rev_ids = {s["active_revision_id"] for s in active_sources if s.get("status") == "ingested" and s.get("active_revision_id")}
    if active_rev_ids != indexed_revision_ids:
        return True, "Active source revisions changed."
    return False, None
