"""
Staleness evaluation for Step 60: Project and Workspace Memory.
Never infers staleness from age alone.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.memory.project.artifact_awareness import evaluate_artifact_reference
from sovereign_backend.memory.project.repository_awareness import evaluate_repository_reference


def evaluate_item_staleness(
    item: dict[str, Any],
    *,
    project_archived: bool = False,
    revoked_workspace_ids: set[str] | None = None,
    current_head_commit: str | None = None,
    existing_relative_paths: set[str] | None = None,
    available_command_profiles: set[str] | None = None,
    artifact_revisions: dict[str, int | str] | None = None,
    unavailable_artifact_ids: set[str] | None = None,
    superseded_decision_ids: set[str] | None = None,
) -> tuple[str, str]:
    if project_archived:
        return "stale", "Project is archived."
    ws_id = item.get("workspace_id")
    if ws_id and revoked_workspace_ids and ws_id in revoked_workspace_ids:
        return "invalid-reference", f"Workspace root '{ws_id}' was revoked."

    sv = item.get("structured_value") or {}
    dec_id = sv.get("decision_id")
    if dec_id and superseded_decision_ids and dec_id in superseded_decision_ids:
        return "stale", f"Architecture decision '{dec_id}' was superseded."

    repo_res = evaluate_repository_reference(
        item,
        current_head_commit=current_head_commit,
        existing_relative_paths=existing_relative_paths,
        available_command_profiles=available_command_profiles,
    )
    if repo_res is not None:
        return repo_res

    art_res = evaluate_artifact_reference(
        item,
        artifact_revisions=artifact_revisions,
        unavailable_artifact_ids=unavailable_artifact_ids,
    )
    if art_res is not None:
        return art_res

    return "current", "All referenced commits, paths, commands, and artifacts are current."
