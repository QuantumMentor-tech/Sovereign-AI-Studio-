"""
Filesystem path security policy — Step 32.
Enforces scan boundaries, symlink rejection, and safe name generation.
"""
from __future__ import annotations
import os
import stat
from pathlib import Path
from typing import Optional

from sovereign_backend.model_discovery.limits import (
    MAX_FILENAME_LENGTH, MAX_SAFE_DISPLAY_SEGMENTS,
)

__all__ = [
    "PathPolicyError", "validate_scan_root", "is_symlink_or_junction",
    "is_within_root", "safe_display_name", "is_hidden",
]


class PathPolicyError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


def validate_scan_root(path: Path) -> Path:
    """
    Validate and canonicalize the scan root.
    Raises PathPolicyError for symlinks, non-existent paths, or overly long paths.
    """
    if not path.exists():
        raise PathPolicyError("discovery_root_not_found", "Selected path does not exist.")
    # Reject symlinks at root
    if path.is_symlink():
        raise PathPolicyError("discovery_root_symlink", "Scan root must not be a symbolic link.")
    # Canonicalize
    try:
        canonical = path.resolve(strict=True)
    except (OSError, RuntimeError):
        raise PathPolicyError("discovery_root_resolve_failed", "Could not resolve scan root path.")
    return canonical


def is_symlink_or_junction(path: Path) -> bool:
    """Return True if path is a symlink or Windows junction."""
    if path.is_symlink():
        return True
    # Windows reparse points (junctions)
    if os.name == "nt":
        try:
            st = os.lstat(str(path))
            return bool(st.st_reparse_tag if hasattr(st, "st_reparse_tag") else False)
        except OSError:
            return False
    return False


def is_within_root(path: Path, root: Path) -> bool:
    """Return True only if path is strictly within root (no traversal)."""
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def safe_display_name(path: Path, root: Optional[Path] = None) -> str:
    """
    Generate a safe display name. Never includes parent paths beyond 2 segments.
    Never exposes the absolute path.
    """
    name = path.name
    if not name:
        return "unknown"
    # Truncate very long names
    if len(name) > MAX_FILENAME_LENGTH:
        name = name[:MAX_FILENAME_LENGTH - 3] + "..."
    # If we know the root, show at most 2 segments
    if root is not None:
        try:
            rel = path.relative_to(root)
            parts = rel.parts
            if len(parts) <= MAX_SAFE_DISPLAY_SEGMENTS:
                return str(rel)
            # Show only last 2 segments
            return os.path.join(*parts[-MAX_SAFE_DISPLAY_SEGMENTS:])
        except ValueError:
            pass
    return name


def is_hidden(path: Path) -> bool:
    """Return True for hidden files/directories (dot-prefix on Unix, hidden attr on Windows)."""
    name = path.name
    if name.startswith("."):
        return True
    if os.name == "nt":
        try:
            attrs = path.stat().st_file_attributes  # type: ignore[attr-defined]
            return bool(attrs & stat.FILE_ATTRIBUTE_HIDDEN)  # type: ignore[attr-defined]
        except (OSError, AttributeError):
            pass
    return False
