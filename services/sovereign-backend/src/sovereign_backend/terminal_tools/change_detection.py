"""
Sandbox change detection for Step 53 (`ephemeral-write` mode).
Compares pre-execution snapshot manifest against post-execution sandbox files.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from sovereign_backend.workspace_tools.protected_files import is_protected_relative_path
from sovereign_backend.workspace_tools.symlink_policy import is_reparse_or_symlink
from sovereign_backend.workspace_tools.text_detection import is_binary_bytes


def detect_sandbox_changes(
    *,
    snapshot_dir: Path,
    pre_manifest: dict[str, str],
) -> list[dict[str, Any]]:
    post_files: dict[str, Path] = {}
    if snapshot_dir.exists():
        for p in sorted(snapshot_dir.rglob("*")):
            if p.is_dir() or is_reparse_or_symlink(p):
                continue
            rel = p.relative_to(snapshot_dir).as_posix()
            if is_protected_relative_path(rel):
                continue
            post_files[rel] = p

    changes: list[dict[str, Any]] = []
    # Created or modified
    for rel, path in post_files.items():
        data = path.read_bytes()
        if is_binary_bytes(data):
            continue
        post_digest = hashlib.sha256(data).hexdigest()
        if rel not in pre_manifest:
            changes.append({
                "change_kind": "created",
                "relative_path": rel,
                "old_digest": None,
                "new_digest": post_digest,
                "content_text": data.decode("utf-8"),
            })
        elif pre_manifest[rel] != post_digest:
            changes.append({
                "change_kind": "modified",
                "relative_path": rel,
                "old_digest": pre_manifest[rel],
                "new_digest": post_digest,
                "content_text": data.decode("utf-8"),
            })

    # Removed -> quarantine proposal
    for rel, old_digest in pre_manifest.items():
        if rel not in post_files:
            changes.append({
                "change_kind": "removed",
                "relative_path": rel,
                "old_digest": old_digest,
                "new_digest": None,
                "content_text": None,
            })

    return changes
