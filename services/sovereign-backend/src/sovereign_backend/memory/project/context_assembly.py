"""
Project-scoped context assembly order and user-preference override explanations for Step 60.
"""
from __future__ import annotations

from typing import Any


def assemble_project_context_sections(
    *,
    selected_items: list[dict[str, Any]],
    accepted_decisions: list[dict[str, Any]],
    user_memories: list[dict[str, Any]] | None = None,
    overrides: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "assembly_order": [
            "core-sovereign-policies",
            "project-security-and-do-not-change-rules",
            "accepted-architecture-decisions",
            "technology-and-dependency-decisions",
            "workflow-and-command-instructions",
            "workspace-rules",
            "repository-and-file-role-references",
            "known-limitations",
            "step59-user-preferences",
            "step58-session-memory",
            "recent-session-messages",
        ],
        "project_items": selected_items,
        "accepted_decisions": accepted_decisions,
        "user_memories": user_memories or [],
        "project_overrides": overrides or [],
    }
