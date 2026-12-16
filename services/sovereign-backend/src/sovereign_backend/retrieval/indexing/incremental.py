"""
Incremental indexing helpers for Step 62.
"""
from __future__ import annotations


def compute_incremental_revisions(
    active_revision_ids: set[str],
    already_indexed_revision_ids: set[str],
) -> tuple[set[str], set[str]]:
    to_add = active_revision_ids - already_indexed_revision_ids
    to_remove = already_indexed_revision_ids - active_revision_ids
    return to_add, to_remove
