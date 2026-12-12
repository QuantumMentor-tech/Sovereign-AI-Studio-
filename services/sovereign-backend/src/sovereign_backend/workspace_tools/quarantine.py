"""
Reversible quarantine and restoration for Step 52 (replaces permanent deletion).
"""
from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from sovereign_backend.workspace_tools.file_type_policy import assert_regular_file_or_dir
from sovereign_backend.workspace_tools.models import QuarantineItemRecord, utc_now_iso
from sovereign_backend.workspace_tools.path_policy import resolve_confined_path
from sovereign_backend.workspace_tools.protected_files import is_protected_relative_path
from sovereign_backend.workspace_tools.repository import WorkspaceToolsRepository
from sovereign_backend.workspace_tools.symlink_policy import assert_not_symlink_or_reparse
from sovereign_backend.workspace_tools.text_detection import compute_bytes_digest


class QuarantineError(ValueError):
    """Raised when quarantine or restore fails validation or checksum checks."""


def move_to_quarantine(
    repo: WorkspaceToolsRepository,
    *,
    quarantine_dir: Path,
    workspace_root_id: str,
    root_canonical_path: str,
    relative_path: str,
) -> QuarantineItemRecord:
    norm_rel, target = resolve_confined_path(root_canonical_path, relative_path)
    if is_protected_relative_path(norm_rel):
        raise PermissionError("Protected paths cannot be quarantined.")
    if not target.exists():
        raise FileNotFoundError(f"Target '{norm_rel}' does not exist.")
    kind = assert_regular_file_or_dir(target)

    quarantine_dir.mkdir(parents=True, exist_ok=True)
    qid = f"quar_{uuid.uuid4().hex[:12]}"
    storage_name = f"{qid}_{target.name}"
    dest = quarantine_dir / storage_name

    if kind == "file":
        data = target.read_bytes()
        digest = compute_bytes_digest(data)
        byte_size = len(data)
    else:
        digest = compute_bytes_digest(norm_rel.encode("utf-8"))
        byte_size = 0

    shutil.move(str(target), str(dest))

    rec = QuarantineItemRecord(
        quarantine_id=qid,
        workspace_root_id=workspace_root_id,
        original_relative_path=norm_rel,
        item_kind=kind,
        quarantine_storage_name=storage_name,
        content_sha256=digest,
        byte_size=byte_size,
        state="quarantined",
        quarantined_at=utc_now_iso(),
        restored_at=None,
    )
    repo.create_quarantine_item(rec)
    return rec


def restore_from_quarantine(
    repo: WorkspaceToolsRepository,
    *,
    quarantine_dir: Path,
    quarantine_id: str,
    root_canonical_path: str,
) -> QuarantineItemRecord:
    item = repo.get_quarantine_item(quarantine_id)
    if item is None:
        raise LookupError(f"Quarantine item '{quarantine_id}' not found.")
    if item.state != "quarantined":
        raise QuarantineError(f"Quarantine item '{quarantine_id}' is not in quarantined state ({item.state}).")

    src = quarantine_dir / item.quarantine_storage_name
    if not src.exists():
        raise FileNotFoundError("Quarantined payload is missing from storage.")

    if item.item_kind == "file":
        actual_digest = compute_bytes_digest(src.read_bytes())
        if actual_digest != item.content_sha256:
            raise QuarantineError("Quarantine checksum mismatch; restoration aborted.")

    _, dst = resolve_confined_path(root_canonical_path, item.original_relative_path)
    if dst.exists():
        raise FileExistsError(f"Original destination '{item.original_relative_path}' already exists.")
    if not dst.parent.exists():
        raise FileNotFoundError("Original parent directory no longer exists.")
    assert_not_symlink_or_reparse(dst.parent)

    shutil.move(str(src), str(dst))
    now = utc_now_iso()
    repo.mark_quarantine_restored(quarantine_id, now)
    item.state = "restored"
    item.restored_at = now
    return item
