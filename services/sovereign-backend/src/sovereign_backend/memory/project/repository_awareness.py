"""
Repository-state awareness helpers for Step 60 (metadata-only; never scans repos automatically).
"""
from __future__ import annotations

from typing import Any


def evaluate_repository_reference(
    item: dict[str, Any],
    *,
    current_head_commit: str | None = None,
    existing_relative_paths: set[str] | None = None,
    available_command_profiles: set[str] | None = None,
) -> tuple[str, str] | None:
    sv = item.get("structured_value") or {}
    rel_path = sv.get("relative_path")
    if rel_path and existing_relative_paths is not None and rel_path not in existing_relative_paths:
        return "invalid-reference", f"Referenced relative_path '{rel_path}' no longer exists."

    profile_id = sv.get("command_profile_id")
    if profile_id and available_command_profiles is not None and profile_id not in available_command_profiles:
        return "stale", f"Referenced command profile '{profile_id}' is unavailable."

    ref_commit = sv.get("head_commit")
    if ref_commit and current_head_commit and ref_commit != current_head_commit:
        return "possibly-stale", f"Repository HEAD changed from {ref_commit} to {current_head_commit}."

    return None
