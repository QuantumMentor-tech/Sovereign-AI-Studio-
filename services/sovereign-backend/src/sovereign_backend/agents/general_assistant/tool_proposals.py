"""
Safe tool proposal construction and approval/execution transitions for Step 64.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sovereign_backend.agents.general_assistant.action_preview import build_action_preview
from sovereign_backend.agents.general_assistant.models import (
    ProposalStatus,
    ToolProposalRecord,
)


def create_tool_proposal_from_prompt(
    *,
    assistant_session_id: str,
    session_id: str,
    response_id: str,
    prompt: str,
) -> ToolProposalRecord:
    lower = prompt.lower()
    if "git" in lower:
        tool_id = "git.status"
        action_type = "read_repository_status"
        scope = "Approved local repository status (read-only)"
        risk = "low"
        reversible = True
    elif "search" in lower:
        tool_id = "workspace.search_text"
        action_type = "search_workspace"
        scope = "Approved workspace root (read-only text search)"
        risk = "low"
        reversible = True
    else:
        tool_id = "workspace.list_dir"
        action_type = "list_workspace_directory"
        scope = "Approved workspace root (read-only listing)"
        risk = "low"
        reversible = True

    params = {"query_summary": prompt.strip()[:120]}
    preview_summary = build_action_preview(
        tool_id=tool_id,
        action_type=action_type,
        scope_summary=scope,
        parameters_redacted=params,
        risk_level=risk,
        reversible=reversible,
    )
    return ToolProposalRecord(
        proposal_id=f"gaprop-{uuid.uuid4().hex[:12]}",
        assistant_session_id=assistant_session_id,
        session_id=session_id,
        response_id=response_id,
        tool_id=tool_id,
        action_type=action_type,
        risk_level=risk,
        scope_summary=scope,
        parameters_redacted=params,
        preview_summary=preview_summary,
        reversible=reversible,
        status=ProposalStatus.PENDING_APPROVAL,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
