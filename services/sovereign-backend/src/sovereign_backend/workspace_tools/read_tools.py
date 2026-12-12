"""
Read-only workspace tools: `workspace.list`, `workspace.stat`, `workspace.read-text`.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.workspace_tools.file_type_policy import assert_regular_file_or_dir
from sovereign_backend.workspace_tools.models import (
    MAX_LISTING_DEPTH,
    MAX_LISTING_ENTRIES,
    MAX_TEXT_READ_BYTES,
    MAX_TEXT_READ_LINES,
    MAX_TEXT_READ_OUTPUT_BYTES,
)
from sovereign_backend.workspace_tools.path_policy import resolve_confined_path
from sovereign_backend.workspace_tools.protected_files import (
    contains_secret_signature,
    is_protected_relative_path,
)
from sovereign_backend.workspace_tools.symlink_policy import is_reparse_or_symlink
from sovereign_backend.workspace_tools.text_detection import (
    compute_bytes_digest,
    decode_utf8_text,
    is_binary_bytes,
)


def workspace_list(
    root_canonical_path: str,
    *,
    relative_path: str = "",
    maximum_depth: int = 1,
    include_hidden: bool = False,
) -> dict[str, Any]:
    depth_cap = min(max(1, maximum_depth), MAX_LISTING_DEPTH)
    norm_rel, target = resolve_confined_path(root_canonical_path, relative_path, allow_empty=True)
    if not target.exists() or not target.is_dir():
        raise FileNotFoundError("Target directory does not exist.")
    assert_regular_file_or_dir(target)

    entries: list[dict[str, Any]] = []
    truncated = False
    warnings: list[str] = []

    def walk(cur: Path, cur_rel: str, depth: int) -> None:
        nonlocal truncated
        if depth > depth_cap or truncated:
            return
        for child in sorted(cur.iterdir(), key=lambda p: p.name.lower()):
            if len(entries) >= MAX_LISTING_ENTRIES:
                truncated = True
                warnings.append("listing_entry_limit_reached")
                return
            name = child.name
            if not include_hidden and name.startswith("."):
                continue
            rel = f"{cur_rel}/{name}" if cur_rel else name
            if is_reparse_or_symlink(child):
                entries.append({
                    "relative_path": rel,
                    "entry_kind": "blocked-symlink",
                    "protected": True,
                })
                continue
            protected = is_protected_relative_path(rel)
            if protected:
                entries.append({
                    "relative_path": rel,
                    "entry_kind": "protected",
                    "protected": True,
                })
                continue
            kind = "directory" if child.is_dir() else "file"
            entries.append({
                "relative_path": rel,
                "entry_kind": kind,
                "protected": False,
            })
            if kind == "directory" and depth < depth_cap:
                walk(child, rel, depth + 1)

    walk(target, norm_rel, 1)
    return {"entries": entries, "truncated": truncated, "warning_codes": warnings}


def workspace_stat(root_canonical_path: str, *, relative_path: str) -> dict[str, Any]:
    norm_rel, target = resolve_confined_path(root_canonical_path, relative_path, allow_empty=False)
    if not target.exists():
        raise FileNotFoundError("Target entry does not exist.")
    kind = assert_regular_file_or_dir(target)
    st = os.lstat(target)
    protected = is_protected_relative_path(norm_rel)
    binary = False
    digest = ""
    if kind == "file" and not protected:
        size = st.st_size
        if size <= MAX_TEXT_READ_BYTES:
            data = target.read_bytes()
            binary = is_binary_bytes(data)
            digest = compute_bytes_digest(data)
    modified_at = datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat()
    return {
        "relative_path": norm_rel,
        "entry_kind": kind,
        "size_bytes": 0 if protected else st.st_size,
        "modified_at": modified_at,
        "readable_by_tool": kind == "file" and not protected and not binary,
        "writable_by_tool": kind == "file" and not protected and not binary,
        "protected": protected,
        "binary": binary,
        "revision_digest": digest,
    }


def workspace_read_text(
    root_canonical_path: str,
    *,
    relative_path: str,
    start_line: int = 1,
    maximum_lines: int = 200,
    expected_revision_digest: str | None = None,
) -> dict[str, Any]:
    norm_rel, target = resolve_confined_path(root_canonical_path, relative_path, allow_empty=False)
    if is_protected_relative_path(norm_rel):
        raise PermissionError("Access to protected file is blocked.")
    if not target.exists():
        raise FileNotFoundError("Target file does not exist.")
    kind = assert_regular_file_or_dir(target)
    if kind != "file":
        raise IsADirectoryError("Target is a directory, not a regular file.")

    size = target.stat().st_size
    if size > MAX_TEXT_READ_BYTES:
        raise ValueError(f"File size ({size} bytes) exceeds 2 MiB text read limit.")

    data = target.read_bytes()
    digest = compute_bytes_digest(data)
    if expected_revision_digest and digest != expected_revision_digest:
        raise ValueError("workspace-change-conflict: expected_revision_digest mismatch.")

    text = decode_utf8_text(data)
    if contains_secret_signature(text):
        raise PermissionError("File contains secret signature and cannot be read by tools.")

    lines = text.splitlines()
    total_lines = len(lines)
    s_idx = max(0, start_line - 1)
    max_l = min(max(1, maximum_lines), MAX_TEXT_READ_LINES)
    slice_lines = lines[s_idx : s_idx + max_l]
    content = "\n".join(slice_lines)
    truncated = (s_idx + len(slice_lines)) < total_lines

    if len(content.encode("utf-8")) > MAX_TEXT_READ_OUTPUT_BYTES:
        encoded = content.encode("utf-8")[:MAX_TEXT_READ_OUTPUT_BYTES]
        content = encoded.decode("utf-8", errors="ignore")
        truncated = True

    return {
        "relative_path": norm_rel,
        "line_start": s_idx + 1,
        "line_end": s_idx + len(slice_lines),
        "total_line_count": total_lines,
        "content": content,
        "revision_digest": digest,
        "truncated": truncated,
    }
