"""
Validated RAG run state machine for Step 63.
"""
from __future__ import annotations

from sovereign_backend.rag.models import TERMINAL_RAG_STATES

_ALLOWED: dict[str, frozenset[str]] = {
    "created": frozenset({"validating", "cancelling", "cancelled", "failed", "interrupted"}),
    "validating": frozenset({"retrieving", "packing", "cancelling", "cancelled", "failed", "interrupted"}),
    "retrieving": frozenset({"filtering", "cancelling", "cancelled", "failed", "interrupted"}),
    "filtering": frozenset({"packing", "cancelling", "cancelled", "failed", "interrupted"}),
    "packing": frozenset({"awaiting-external-approval", "generating", "completed", "cancelling", "cancelled", "failed", "interrupted"}),
    "awaiting-external-approval": frozenset({"generating", "cancelling", "cancelled", "failed", "interrupted"}),
    "generating": frozenset({"validating-answer", "cancelling", "cancelled", "failed", "interrupted"}),
    "validating-answer": frozenset({"completed", "completed-with-warnings", "cancelling", "cancelled", "failed", "interrupted"}),
    "cancelling": frozenset({"cancelled", "failed", "interrupted"}),
}


def validate_rag_transition(current_state: str, next_state: str) -> str:
    if current_state in TERMINAL_RAG_STATES:
        raise ValueError(f"Terminal RAG state '{current_state}' cannot transition to '{next_state}'.")
    if next_state not in _ALLOWED.get(current_state, frozenset()):
        raise ValueError(f"Invalid RAG state transition: '{current_state}' -> '{next_state}'.")
    return next_state
