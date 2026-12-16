"""
Architecture Decision Record (ADR) helpers for Step 60.
Accepted decisions are immutable; changes create a linked superseding decision.
"""
from __future__ import annotations

from sovereign_backend.memory.project.models import ADR_STATUSES


class ImmutableDecisionError(PermissionError):
    """Raised when attempting to overwrite an accepted architecture decision."""


def validate_adr_status(status: str) -> str:
    clean = (status or "proposed").strip().lower()
    if clean not in ADR_STATUSES:
        raise ValueError(f"Unsupported ADR status '{clean}'.")
    return clean


def assert_decision_mutable(current_status: str, new_status: str | None = None) -> None:
    if current_status == "accepted" and new_status not in {"deprecated", "superseded"}:
        raise ImmutableDecisionError(
            "Accepted architecture decisions are immutable; create a superseding decision instead."
        )
