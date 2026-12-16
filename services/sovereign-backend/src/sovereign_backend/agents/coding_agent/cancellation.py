"""
Safe task cancellation semantics for Step 65: Sovereign Coding Agent.
Cancels pending non-applied proposals while preserving already applied approved changes and snapshots.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sovereign_backend.agents.coding_agent.models import (
    CodingChangeItem,
    CodingChangeStatus,
    CodingTaskState,
)


def cancel_pending_changes(changes: list[CodingChangeItem]) -> list[str]:
    """Return change_ids of pending proposals to mark rejected/cancelled."""
    return [
        c.change_id
        for c in changes
        if c.status == CodingChangeStatus.PENDING_APPROVAL
    ]


def cancelled_task_metadata() -> tuple[CodingTaskState, str]:
    return CodingTaskState.CANCELLED, datetime.now(timezone.utc).isoformat()
