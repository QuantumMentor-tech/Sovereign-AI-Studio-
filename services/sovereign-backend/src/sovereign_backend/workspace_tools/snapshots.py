"""
Bounded change snapshots for Step 52 rollback support.
"""
from __future__ import annotations

import base64
import uuid

from sovereign_backend.workspace_tools.models import (
    MAX_SNAPSHOT_ITEM_BYTES,
    MAX_SNAPSHOT_TOTAL_BYTES,
    MAX_SNAPSHOTS_PER_WORKSPACE,
    ChangeSnapshotRecord,
    utc_now_iso,
)
from sovereign_backend.workspace_tools.repository import WorkspaceToolsRepository
from sovereign_backend.workspace_tools.text_detection import compute_bytes_digest


class SnapshotLimitError(ValueError):
    """Raised when a snapshot exceeds per-item or per-workspace bounds."""


def create_bounded_snapshot(
    repo: WorkspaceToolsRepository,
    *,
    workspace_root_id: str,
    operation_kind: str,
    original_relative_path: str,
    destination_relative_path: str | None = None,
    prior_bytes: bytes | None = None,
    post_digest: str | None = None,
) -> ChangeSnapshotRecord:
    byte_size = len(prior_bytes) if prior_bytes is not None else 0
    if byte_size > MAX_SNAPSHOT_ITEM_BYTES:
        raise SnapshotLimitError(f"Snapshot size ({byte_size}) exceeds 2 MiB limit.")

    cnt, total = repo.get_snapshot_usage(workspace_root_id)
    if cnt >= MAX_SNAPSHOTS_PER_WORKSPACE:
        raise SnapshotLimitError(f"Workspace snapshot count limit ({MAX_SNAPSHOTS_PER_WORKSPACE}) reached.")
    if total + byte_size > MAX_SNAPSHOT_TOTAL_BYTES:
        raise SnapshotLimitError("Workspace snapshot total byte limit (100 MiB) exceeded.")

    snap = ChangeSnapshotRecord(
        snapshot_id=f"wssnap_{uuid.uuid4().hex[:12]}",
        workspace_root_id=workspace_root_id,
        operation_kind=operation_kind,
        original_relative_path=original_relative_path,
        destination_relative_path=destination_relative_path,
        prior_existed=prior_bytes is not None,
        prior_bytes_b64=base64.b64encode(prior_bytes).decode("ascii") if prior_bytes is not None else None,
        prior_digest=compute_bytes_digest(prior_bytes) if prior_bytes is not None else None,
        post_digest=post_digest,
        byte_size=byte_size,
        created_at=utc_now_iso(),
    )
    repo.create_snapshot(snap)
    return snap
