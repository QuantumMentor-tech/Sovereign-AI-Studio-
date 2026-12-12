"""
Workspace change rollback engine for Step 52 (`workspace.rollback-change`).
Refuses to overwrite newer user edits (raises `rollback-conflict`).
"""
from __future__ import annotations

import base64
import uuid

from sovereign_backend.workspace_tools.atomic_writes import atomic_write_utf8
from sovereign_backend.workspace_tools.models import RollbackOperationRecord, utc_now_iso
from sovereign_backend.workspace_tools.move_copy import move_within_root
from sovereign_backend.workspace_tools.path_policy import resolve_confined_path
from sovereign_backend.workspace_tools.repository import WorkspaceToolsRepository
from sovereign_backend.workspace_tools.root_registry import WorkspaceRootRegistry
from sovereign_backend.workspace_tools.text_detection import compute_bytes_digest


class RollbackConflictError(ValueError):
    """Raised when current workspace state diverges from post-operation digest."""


def rollback_change_operation(
    *,
    repo: WorkspaceToolsRepository,
    roots: WorkspaceRootRegistry,
    change_operation_id: str,
    authorization_grant_id: str,
) -> RollbackOperationRecord:
    op = repo.get_operation(change_operation_id)
    if op is None:
        raise LookupError(f"Change operation '{change_operation_id}' not found.")
    if not op.snapshot_id:
        raise ValueError("Change operation has no rollback snapshot.")

    snap = repo.get_snapshot(op.snapshot_id)
    if snap is None:
        raise LookupError("Rollback snapshot not found.")

    root = roots.require_active_root(op.workspace_root_id)
    now = utc_now_iso()

    if snap.operation_kind in {"create-text", "replace-text"}:
        _, target = resolve_confined_path(root.private_canonical_path, snap.original_relative_path)
        if snap.post_digest:
            if not target.exists():
                raise RollbackConflictError("rollback-conflict: target file missing.")
            actual_digest = compute_bytes_digest(target.read_bytes())
            if actual_digest != snap.post_digest:
                raise RollbackConflictError(
                    "rollback-conflict: file was modified after operation; refusing to overwrite newer edits."
                )
        if not snap.prior_existed:
            if target.exists():
                target.unlink()
        else:
            prior_bytes = base64.b64decode(snap.prior_bytes_b64 or "")
            atomic_write_utf8(target, prior_bytes.decode("utf-8"))
    elif snap.operation_kind == "move" and snap.destination_relative_path:
        move_within_root(
            root.private_canonical_path,
            source_rel=snap.destination_relative_path,
            dest_rel=snap.original_relative_path,
        )
    elif snap.operation_kind == "create-directory":
        _, target = resolve_confined_path(root.private_canonical_path, snap.original_relative_path)
        if target.exists() and target.is_dir():
            target.rmdir()

    rb = RollbackOperationRecord(
        rollback_operation_id=f"wsrb_{uuid.uuid4().hex[:12]}",
        change_operation_id=op.change_operation_id,
        workspace_root_id=op.workspace_root_id,
        snapshot_id=snap.snapshot_id,
        authorization_grant_id=authorization_grant_id,
        state="completed",
        failure_code=None,
        created_at=now,
        completed_at=utc_now_iso(),
    )
    repo.record_rollback_operation(rb)
    return rb
