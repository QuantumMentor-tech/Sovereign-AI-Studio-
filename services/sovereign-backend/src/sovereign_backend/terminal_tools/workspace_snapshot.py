"""
Ephemeral workspace snapshot creation for Step 53 sandboxed terminal execution.
Excludes protected files, `.git`, Sovereign internal data, symlinks, and reparse points.
"""
from __future__ import annotations

import hashlib
import os
import shutil
from dataclasses import dataclass
from pathlib import Path

from sovereign_backend.terminal_tools.models import (
    MAX_SNAPSHOT_DEPTH,
    MAX_SNAPSHOT_ENTRIES,
    MAX_SNAPSHOT_FILE_BYTES,
    MAX_SNAPSHOT_TOTAL_BYTES,
)
from sovereign_backend.workspace_tools.protected_files import is_protected_relative_path
from sovereign_backend.workspace_tools.symlink_policy import is_reparse_or_symlink


class SnapshotCreationError(ValueError):
    """Raised when workspace snapshot exceeds bounds or encounters unsafe files."""


@dataclass
class EphemeralSnapshot:
    snapshot_dir: Path
    manifest: dict[str, str]  # relative_path -> sha256
    entry_count: int
    total_bytes: int


def create_ephemeral_workspace_snapshot(
    *,
    workspace_root: Path,
    snapshot_dir: Path,
) -> EphemeralSnapshot:
    root = workspace_root.resolve(strict=True)
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, str] = {}
    total_bytes = 0
    entry_count = 0

    def walk(src_dir: Path, rel_prefix: str, depth: int) -> None:
        nonlocal total_bytes, entry_count
        if depth > MAX_SNAPSHOT_DEPTH:
            raise SnapshotCreationError(f"Workspace exceeds maximum snapshot depth ({MAX_SNAPSHOT_DEPTH}).")
        for child in sorted(src_dir.iterdir(), key=lambda p: p.name.lower()):
            if is_reparse_or_symlink(child):
                continue
            rel = f"{rel_prefix}/{child.name}" if rel_prefix else child.name
            if is_protected_relative_path(rel):
                continue
            if child.is_dir():
                (snapshot_dir / rel).mkdir(parents=True, exist_ok=True)
                walk(child, rel, depth + 1)
                continue
            if not child.is_file():
                continue
            entry_count += 1
            if entry_count > MAX_SNAPSHOT_ENTRIES:
                raise SnapshotCreationError(f"Workspace exceeds maximum snapshot entries ({MAX_SNAPSHOT_ENTRIES}).")
            size = child.stat().st_size
            if size > MAX_SNAPSHOT_FILE_BYTES:
                raise SnapshotCreationError(f"File '{rel}' exceeds 20 MiB snapshot file limit.")
            if total_bytes + size > MAX_SNAPSHOT_TOTAL_BYTES:
                raise SnapshotCreationError("Workspace exceeds 500 MiB total snapshot size limit.")
            total_bytes += size
            dst = snapshot_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(child, dst)
            manifest[rel] = hashlib.sha256(dst.read_bytes()).hexdigest()

    walk(root, "", 1)
    return EphemeralSnapshot(
        snapshot_dir=snapshot_dir,
        manifest=manifest,
        entry_count=entry_count,
        total_bytes=total_bytes,
    )
