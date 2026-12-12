"""
Tool authorization binding for Step 51.
Verifies Step 48 single-use authorization grant covers tool invocation.
"""
from __future__ import annotations

from typing import Any


class ToolAuthorizationError(ValueError):
    """Raised when tool invocation lacks a valid Step 48 authorization grant."""


def verify_tool_authorization(
    auth_service: Any,
    authorization_grant_id: str,
    *,
    plan_step_id: str,
    agent_id: str,
    skill_id: str,
) -> Any:
    if auth_service is None:
        raise ToolAuthorizationError("Authorization service is unavailable.")
    grant = auth_service.get_grant(authorization_grant_id)
    if grant is None:
        raise ToolAuthorizationError(f"Authorization grant '{authorization_grant_id}' not found.")
    if grant.status not in {"active", "consumed"}:
        raise ToolAuthorizationError(
            f"Authorization grant '{authorization_grant_id}' is invalid (status={grant.status})."
        )
    subj = grant.subject
    if subj.plan_step_id != plan_step_id or subj.agent_id != agent_id or subj.skill_id != skill_id:
        raise ToolAuthorizationError("Authorization grant subject mismatch for tool invocation.")
    return grant
