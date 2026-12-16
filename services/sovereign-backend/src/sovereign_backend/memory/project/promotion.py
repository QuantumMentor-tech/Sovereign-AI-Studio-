"""
Step 58 session-memory to Step 60 project-memory promotion validation.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sovereign_backend.memory.service import SessionMemoryService


class ProjectPromotionError(ValueError):
    """Raised when a Step 58 session item is not eligible for project promotion."""


def validate_session_item_for_project(
    session_memory: SessionMemoryService,
    *,
    project_id: str,
    session_id: str,
    session_memory_item_id: str,
) -> dict[str, Any]:
    settings = session_memory.get_or_default_settings(session_id, project_id=project_id)
    if settings.get("project_id") != project_id:
        raise ProjectPromotionError(
            f"Session '{session_id}' belongs to project '{settings.get('project_id')}', not '{project_id}'."
        )

    sess_item = session_memory.repo.get_item(session_id, session_memory_item_id)
    if sess_item is None:
        raise ProjectPromotionError(
            f"Session memory item '{session_memory_item_id}' not found in session '{session_id}'."
        )
    if sess_item.get("project_id") != project_id:
        raise ProjectPromotionError("Session memory item does not belong to target project.")
    if sess_item.get("status") != "approved":
        raise ProjectPromotionError(
            f"Only approved session memories may be promoted (status: '{sess_item.get('status')}')."
        )
    if sess_item.get("memory_type") == "preference-for-current-session":
        raise ProjectPromotionError(
            "Session-only personal preferences must not be promoted into project memory."
        )
    if sess_item.get("expires_at"):
        parsed = datetime.fromisoformat(sess_item["expires_at"].replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        if parsed <= datetime.now(timezone.utc):
            raise ProjectPromotionError("Expired session memory cannot be promoted.")

    open_conflicts = [
        c
        for c in session_memory.repo.list_conflicts(session_id)
        if c.get("resolution_state") == "open"
    ]
    for conf in open_conflicts:
        if session_memory_item_id in {conf.get("memory_item_a_id"), conf.get("memory_item_b_id")}:
            raise ProjectPromotionError(
                "Session memory item has an unresolved contradiction and cannot be promoted."
            )
    return sess_item
