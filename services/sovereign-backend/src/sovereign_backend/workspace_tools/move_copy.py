"""
Within-workspace move, rename, and bounded copy operations for Step 52.
"""
from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path

from sovereign_backend.workspace_tools.file_type_policy import assert_regular_file_or_dir
from sovereign_backend.workspace_tools.models import MAX_COPY_ITEM_BYTES, MAX_RECURSIVE_ENTRIES
from sovereign_backend.workspace_tools.path_policy import resolve_confined_path
from sovereign_backend.workspace_tools.protected_files import is_protected_relative_path
from sovereign_backend.workspace_tools.symlink_policy import assert_not_symlink_or_reparse


def move_within_root(
    root_canonical_path: str,
    *,
    source_rel: str,
    dest_rel: str,
) -> tuple[str, str]:
    src_norm, src_path = resolve_confined_path(root_canonical_path, source_rel)
    dst_norm, dst_path = resolve_confined_path(root_canonical_path, dest_rel)
    if is_protected_relative_path(src_norm) or is_protected_relative_path(dst_norm):
        raise PermissionError("Protected paths cannot be moved or renamed.")
    if not src_path.exists():
        raise FileNotFoundError(f"Source '{src_norm}' does not exist.")
    assert_regular_file_or_dir(src_path)

    case_only = src_norm.lower() == dst_norm.lower() and src_norm != dst_norm
    if dst_path.exists() and not case_only:
        raise FileExistsError(f"Destination '{dst_norm}' already exists.")
    if not dst_path.parent.exists():
        raise FileNotFoundError("Destination parent directory does not exist.")
    assert_not_symlink_or_reparse(dst_path.parent)

    if case_only:
        tmp_path = src_path.parent / f".sov_rename_{uuid.uuid4().hex[:8]}"
        os.replace(src_path, tmp_path)
        os.replace(tmp_path, dst_path)
    else:
        os.replace(src_path, dst_path)
    return src_norm, dst_norm


def copy_within_root(
    root_canonical_path: str,
    *,
    source_rel: str,
    dest_rel: str,
) -> tuple[str, str]:
    src_norm, src_path = resolve_confined_path(root_canonical_path, source_rel)
    dst_norm, dst_path = resolve_confined_path(root_canonical_path, dest_rel)
    if is_protected_relative_path(src_norm) or is_protected_relative_path(dst_norm):
        raise PermissionError("Protected paths cannot be copied.")
    if not src_path.exists():
        raise FileNotFoundError(f"Source '{src_norm}' does not exist.")
    kind = assert_regular_file_or_dir(src_path)
    if dst_path.exists():
        raise FileExistsError(f"Destination '{dst_norm}' already exists.")
    if not dst_path.parent.exists():
        raise FileNotFoundError("Destination parent directory does not exist.")
    assert_not_symlink_or_reparse(dst_path.parent)

    if kind == "file":
        size = src_path.stat().st_size
        if size > MAX_COPY_ITEM_BYTES:
            raise ValueError(f"Copy item size ({size}) exceeds 10 MiB limit.")
        shutil.copyfile(src_path, dst_path)
    else:
        count = 0
        for root_dir, dirs, files in os.walk(src_path):
            for name in dirs + files:
                count += 1
                if count > MAX_RECURSIVE_ENTRIES:
                    raise ValueError(f"Directory copy exceeds {MAX_RECURSIVE_ENTRIES} entry limit.")
                p = Path(root_dir) / name
                assert_not_symlink_or_reparse(p)
        shutil.copytree(src_path, dst_path, symlinks=False)
    return src_norm, dst_norm
