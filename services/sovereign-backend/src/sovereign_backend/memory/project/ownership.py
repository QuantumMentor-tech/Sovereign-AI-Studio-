"""
Ownership and scope validation for Step 60: Project and Workspace Memory.
"""
from __future__ import annotations

from sovereign_backend.memory.project.models import SCOPE_TYPES


class OwnershipValidationError(PermissionError):
    """Raised when project, workspace, or repository ownership rules are violated."""


def validate_ownership(
    *,
    project_id: str,
    scope_type: str,
    workspace_id: str | None = None,
    repository_id: str | None = None,
    requires_workspace_or_repo: bool = False,
    project_archived: bool = False,
    workspace_root_revoked: bool = False,
    is_file_related: bool = False,
) -> tuple[str, str, str | None, str | None]:
    clean_proj = (project_id or "").strip()
    if not clean_proj:
        raise OwnershipValidationError("project_id is mandatory for project memory.")

    if project_archived:
        raise OwnershipValidationError("Archived projects cannot create new memory items or candidates.")

    clean_scope = (scope_type or "project").strip().lower()
    if clean_scope not in SCOPE_TYPES:
        raise ValueError(f"Unsupported scope_type '{clean_scope}'.")

    clean_ws = (workspace_id or "").strip() or None
    clean_repo = (repository_id or "").strip() or None

    if clean_scope == "project":
        if clean_ws is not None or clean_repo is not None:
            raise OwnershipValidationError("Project-wide memory must not bind workspace_id or repository_id.")
    elif clean_scope == "workspace":
        if not clean_ws:
            raise OwnershipValidationError("workspace_id is required when scope_type is 'workspace'.")
        if clean_repo is not None:
            raise OwnershipValidationError("Workspace-scoped memory must not bind repository_id.")
    elif clean_scope == "repository":
        if not clean_ws or not clean_repo:
            raise OwnershipValidationError("Both workspace_id and repository_id are required for repository scope.")

    if requires_workspace_or_repo and clean_scope == "project":
        raise OwnershipValidationError("This category requires 'workspace' or 'repository' scope.")

    if is_file_related and workspace_root_revoked:
        raise OwnershipValidationError("Revoked workspace roots block file-related memory updates.")

    return clean_proj, clean_scope, clean_ws, clean_repo


def assert_immutable_ownership(
    existing: dict[str, str | None],
    *,
    project_id: str | None = None,
    scope_type: str | None = None,
    workspace_id: str | None = None,
    repository_id: str | None = None,
) -> None:
    if project_id is not None and project_id != existing.get("project_id"):
        raise OwnershipValidationError("Project ownership cannot change after creation; create a new item and supersede.")
    if scope_type is not None and scope_type != existing.get("scope_type"):
        raise OwnershipValidationError("Scope type cannot change after creation; create a new item and supersede.")
    if workspace_id is not None and workspace_id != existing.get("workspace_id"):
        raise OwnershipValidationError("Workspace ownership cannot change after creation.")
    if repository_id is not None and repository_id != existing.get("repository_id"):
        raise OwnershipValidationError("Repository ownership cannot change after creation.")
