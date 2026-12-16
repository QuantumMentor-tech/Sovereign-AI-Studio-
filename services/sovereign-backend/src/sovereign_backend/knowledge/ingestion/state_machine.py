"""
Validated ingestion job state machine for Step 61.
Terminal states cannot transition again.
"""
from __future__ import annotations

from sovereign_backend.knowledge.models import TERMINAL_INGESTION_STATES

_ALLOWED_TRANSITIONS: dict[str, frozenset[str]] = {
    "created": frozenset({"validating", "queued", "cancelling", "cancelled", "failed", "interrupted"}),
    "validating": frozenset({"queued", "parsing", "cancelling", "cancelled", "failed", "interrupted"}),
    "queued": frozenset({"parsing", "cancelling", "cancelled", "failed", "interrupted"}),
    "parsing": frozenset({"normalizing", "cancelling", "cancelled", "failed", "interrupted"}),
    "normalizing": frozenset({"extracting", "cancelling", "cancelled", "failed", "interrupted"}),
    "extracting": frozenset({"persisting", "cancelling", "cancelled", "failed", "interrupted"}),
    "persisting": frozenset({"finalizing", "cancelling", "cancelled", "failed", "interrupted"}),
    "finalizing": frozenset({"completed", "cancelling", "cancelled", "failed", "interrupted"}),
    "cancelling": frozenset({"cancelled", "failed", "interrupted"}),
}


def validate_job_transition(current_state: str, next_state: str) -> str:
    if current_state in TERMINAL_INGESTION_STATES:
        raise ValueError(f"Terminal ingestion state '{current_state}' cannot transition to '{next_state}'.")
    allowed = _ALLOWED_TRANSITIONS.get(current_state, frozenset())
    if next_state not in allowed:
        raise ValueError(f"Invalid ingestion state transition: '{current_state}' -> '{next_state}'.")
    return next_state
