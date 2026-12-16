"""
Validated index job state machine for Step 62.
"""
from __future__ import annotations

from sovereign_backend.retrieval.models import TERMINAL_INDEX_JOB_STATES

_ALLOWED: dict[str, frozenset[str]] = {
    "created": frozenset({"validating", "cancelling", "cancelled", "failed", "interrupted"}),
    "validating": frozenset({"chunking", "cancelling", "cancelled", "failed", "interrupted"}),
    "chunking": frozenset({"keyword-indexing", "cancelling", "cancelled", "failed", "interrupted"}),
    "keyword-indexing": frozenset({"embedding", "verifying", "cancelling", "cancelled", "failed", "interrupted"}),
    "embedding": frozenset({"vector-persisting", "cancelling", "cancelled", "failed", "interrupted"}),
    "vector-persisting": frozenset({"verifying", "cancelling", "cancelled", "failed", "interrupted"}),
    "verifying": frozenset({"finalizing", "cancelling", "cancelled", "failed", "interrupted"}),
    "finalizing": frozenset({"completed", "cancelling", "cancelled", "failed", "interrupted"}),
    "cancelling": frozenset({"cancelled", "failed", "interrupted"}),
}


def validate_index_job_transition(current_state: str, next_state: str) -> str:
    if current_state in TERMINAL_INDEX_JOB_STATES:
        raise ValueError(f"Terminal index job state '{current_state}' cannot transition to '{next_state}'.")
    if next_state not in _ALLOWED.get(current_state, frozenset()):
        raise ValueError(f"Invalid index job transition: '{current_state}' -> '{next_state}'.")
    return next_state
