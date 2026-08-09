"""
Source path validation — Step 28.
No file reads. No execution. Symlink rejection. Extension whitelist.
Private paths are never returned through APIs.
"""
from __future__ import annotations
import os
from pathlib import Path

from sovereign_backend.registry.common import DENIED_EXTENSIONS

__all__ = ["validate_source_path", "refresh_availability", "SourceFileInfo"]

# Maximum path length (safe cross-platform limit)
MAX_PATH_LENGTH = 1024

# Approved extensions per entity kind
_MODEL_EXTS: frozenset[str] = frozenset({".gguf", ".safetensors", ".pt", ".pth", ".onnx"})
_DATASET_EXTS: frozenset[str] = frozenset({".jsonl", ".json", ".csv", ".parquet", ".txt"})
_ARTIFACT_EXTS: frozenset[str] = frozenset({
    ".md", ".txt", ".json", ".yaml", ".yml", ".pdf",
    ".png", ".jpg", ".jpeg", ".webp", ".zip",
})

APPROVED_EXTS: dict[str, frozenset[str]] = {
    "model": _MODEL_EXTS,
    "dataset": _DATASET_EXTS,
    "artifact": _ARTIFACT_EXTS,
}


class SourceFileInfo:
    def __init__(self, safe_name: str, size_bytes: int, extension: str) -> None:
        self.safe_name = safe_name
        self.size_bytes = size_bytes
        self.extension = extension


def validate_source_path(
    raw_path: str,
    entity_kind: str,
) -> SourceFileInfo:
    """
    Validate a local source path. Raises ValueError with a safe message on failure.
    Never returns the path itself. Never reads file contents.
    """
    if len(raw_path) > MAX_PATH_LENGTH:
        raise ValueError("source path exceeds maximum length")

    p = Path(raw_path)

    if not p.is_absolute():
        raise ValueError("source path must be absolute")

    # Reject symlinks before existence check to prevent TOCTOU issues
    if p.is_symlink():
        raise ValueError("source path must not be a symbolic link")

    if not p.exists():
        raise ValueError("source file does not exist")

    if not p.is_file():
        raise ValueError("source path must be a regular file")

    # Extension check (case-insensitive)
    ext = p.suffix.lower()
    denied = DENIED_EXTENSIONS
    if ext in denied:
        raise ValueError(f"file type is not allowed (denied extension)")

    approved = APPROVED_EXTS.get(entity_kind, frozenset())
    if approved and ext not in approved:
        raise ValueError(f"file extension '{ext}' is not approved for {entity_kind} records")

    try:
        stat = p.stat()
        size_bytes = stat.st_size
    except OSError:
        raise ValueError("cannot read file metadata")

    if size_bytes < 0:
        raise ValueError("file size is invalid")

    # Safe name = filename only, never the full path
    safe_name = p.name

    return SourceFileInfo(safe_name=safe_name, size_bytes=size_bytes, extension=ext)


def refresh_availability(source_path: str | None) -> tuple[str, str | None, int | None]:
    """
    Check file availability without reading contents.
    Returns (availability_state, safe_name, size_bytes).
    Private path is never returned.
    """
    if source_path is None:
        return "unknown", None, None

    p = Path(source_path)

    try:
        if p.is_symlink():
            return "missing", None, None
        if not p.exists() or not p.is_file():
            return "missing", None, None
        stat = p.stat()
        return "available", p.name, stat.st_size
    except OSError:
        return "missing", None, None
