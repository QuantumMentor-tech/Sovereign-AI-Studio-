"""
Collection scope and ownership validation for Step 61.
"""
from __future__ import annotations

from sovereign_backend.knowledge.models import COLLECTION_SCOPES, COLLECTION_STATES


class CollectionOwnershipError(PermissionError):
    """Raised when collection scope/ownership rules are violated."""


def validate_collection_scope(
    *,
    scope: str,
    project_id: str | None = None,
    workspace_id: str | None = None,
) -> tuple[str, str | None, str | None]:
    clean_scope = (scope or "").strip().lower()
    if clean_scope not in COLLECTION_SCOPES:
        raise ValueError(f"Unsupported collection scope '{clean_scope}'.")
    clean_proj = (project_id or "").strip() or None
    clean_ws = (workspace_id or "").strip() or None

    if clean_scope == "project":
        if not clean_proj:
            raise CollectionOwnershipError("project_id is required for 'project' scope.")
        return clean_scope, clean_proj, None
    if clean_scope == "workspace":
        if not clean_proj or not clean_ws:
            raise CollectionOwnershipError("Both project_id and workspace_id are required for 'workspace' scope.")
        return clean_scope, clean_proj, clean_ws
    if clean_proj is not None or clean_ws is not None:
        raise CollectionOwnershipError("private-user collection must not bind project_id or workspace_id.")
    return clean_scope, None, None


def validate_collection_name(name: str) -> str:
    clean = (name or "").strip()
    if not clean or len(clean) > 160:
        raise ValueError("Collection name must be between 1 and 160 characters.")
    return clean


def validate_collection_state(state: str) -> str:
    clean = (state or "").strip().lower()
    if clean not in COLLECTION_STATES:
        raise ValueError(f"Unsupported collection state '{clean}'.")
    return clean
