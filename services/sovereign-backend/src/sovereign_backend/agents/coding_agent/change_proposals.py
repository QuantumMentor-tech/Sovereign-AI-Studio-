"""
Step 52-aligned change-proposal coordinator for Step 65: Sovereign Coding Agent.
No direct file writes; all changes flow through reviewed proposals.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sovereign_backend.agents.coding_agent.models import (
    CodingChangeItem,
    CodingChangeOperation,
    CodingChangeProposalInput,
    CodingChangeStatus,
)
from sovereign_backend.agents.coding_agent.policy import is_protected_path


def build_change_items(
    *,
    task_id: str,
    change_set_id: str,
    inputs: list[CodingChangeProposalInput],
) -> list[CodingChangeItem]:
    now = datetime.now(timezone.utc).isoformat()
    items: list[CodingChangeItem] = []
    for inp in inputs:
        if is_protected_path(inp.relative_path):
            raise PermissionError(
                f"Protected path cannot be modified or quarantined: {inp.relative_path}"
            )
        diff_lines = len(inp.diff_text.splitlines())
        items.append(
            CodingChangeItem(
                change_id=f"cchg-{uuid.uuid4().hex[:12]}",
                change_set_id=change_set_id,
                task_id=task_id,
                relative_path=inp.relative_path,
                operation=inp.operation,
                current_revision=inp.current_revision,
                proposed_revision=inp.proposed_revision,
                diff_text=inp.diff_text,
                diff_lines=diff_lines,
                reason=inp.reason,
                risk_category=inp.risk_category,
                related_tests=inp.related_tests,
                step52_proposal_id=f"s52prop-{uuid.uuid4().hex[:10]}",
                status=CodingChangeStatus.PENDING_APPROVAL,
                created_at=now,
            )
        )
    return items
