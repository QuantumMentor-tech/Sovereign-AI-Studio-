"""
Relative path normalization and canonical workspace-root confinement for Step 52.
String-prefix checks alone are prohibited; every parent component is verified
against symlinks/reparse points and resolved against the canonical root.
"""
from __future__ import annotations

import urllib.parse
from pathlib import Path

from sovereign_backend.workspace_tools.models import MAX_RELATIVE_PATH_CHARS
from sovereign_backend.workspace_tools.symlink_policy import assert_not_symlink_or_reparse
from sovereign_backend.workspace_tools.unicode_policy import validate_segment_unicode


class PathConfinementError(ValueError):
    """Raised when a relative path is invalid or attempts to escape workspace root."""


def normalize_relative_path(relative_path: str, *, allow_empty: bool = False) -> str:
    if not isinstance(relative_path, str):
        raise PathConfinementError("relative_path must be a string.")
    if "\x00" in relative_path:
        raise PathConfinementError("NUL byte in relative_path.")
    if len(relative_path) > MAX_RELATIVE_PATH_CHARS:
        raise PathConfinementError(f"relative_path exceeds {MAX_RELATIVE_PATH_CHARS} characters.")

    decoded = urllib.parse.unquote(relative_path)
    if ".." in decoded.replace("\\", "/").split("/"):
        raise PathConfinementError("Parent traversal ('..') is prohibited.")

    raw = relative_path.strip()
    if not raw or raw == ".":
        if allow_empty:
            return ""
        raise PathConfinementError("relative_path cannot be empty.")

    if raw.startswith(("/", "\\")) or raw.startswith("file://"):
        raise PathConfinementError("Absolute or URL paths are prohibited.")
    if ":" in raw:
        raise PathConfinementError("Drive prefixes and alternate data streams (':') are prohibited.")

    parts = raw.replace("\\", "/").split("/")
    clean_parts: list[str] = []
    for part in parts:
        if part == "" or part == "." or part == "..":
            raise PathConfinementError(f"Invalid path segment '{part}'.")
        clean_parts.append(validate_segment_unicode(part))

    return "/".join(clean_parts)


def resolve_confined_path(root_canonical_path: str, relative_path: str, *, allow_empty: bool = False) -> tuple[str, Path]:
    root = Path(root_canonical_path).resolve(strict=True)
    assert_not_symlink_or_reparse(root)

    norm_rel = normalize_relative_path(relative_path, allow_empty=allow_empty)
    if not norm_rel:
        return "", root

    current = root
    for seg in norm_rel.split("/"):
        current = current / seg
        if current.exists():
            assert_not_symlink_or_reparse(current)

    resolved = current.resolve(strict=False)
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise PathConfinementError("Resolved path escapes workspace root.") from exc

    return norm_rel, resolved
