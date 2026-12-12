"""
Atomic UTF-8 file write and replacement for Step 52.
Preserves original file on any failure.
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

from sovereign_backend.workspace_tools.models import MAX_TEXT_WRITE_BYTES
from sovereign_backend.workspace_tools.symlink_policy import assert_not_symlink_or_reparse
from sovereign_backend.workspace_tools.text_detection import compute_bytes_digest


class AtomicWriteError(RuntimeError):
    """Raised when atomic write or digest verification fails."""


def atomic_write_utf8(target: Path, content: str, *, expected_pre_digest: str | None = None) -> str:
    encoded = content.encode("utf-8")
    if len(encoded) > MAX_TEXT_WRITE_BYTES:
        raise AtomicWriteError(f"Write size exceeds 2 MiB limit ({len(encoded)} bytes).")

    assert_not_symlink_or_reparse(target)
    if expected_pre_digest is not None:
        if not target.exists():
            raise AtomicWriteError("workspace-change-conflict: target file no longer exists.")
        actual_pre = compute_bytes_digest(target.read_bytes())
        if actual_pre != expected_pre_digest:
            raise AtomicWriteError("workspace-change-conflict: target file modified since proposal.")

    expected_post = compute_bytes_digest(encoded)
    parent = target.parent
    fd, tmp_name = tempfile.mkstemp(prefix=".sovtmp_", dir=str(parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(encoded)
            f.flush()
            os.fsync(f.fileno())
        if compute_bytes_digest(tmp_path.read_bytes()) != expected_post:
            raise AtomicWriteError("Temporary file digest verification failed.")
        os.replace(tmp_path, target)
        if compute_bytes_digest(target.read_bytes()) != expected_post:
            raise AtomicWriteError("Post-replace digest verification failed.")
        return expected_post
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise
