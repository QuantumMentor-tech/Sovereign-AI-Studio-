"""
Sanitized .sovknowledge archive inspection/preview for Step 61.
Blocks path traversal, verifies checksums, never imports executable content.
"""
from __future__ import annotations

import hashlib
import io
import json
import zipfile
from typing import Any


def preview_sovknowledge_archive(archive_bytes: bytes) -> dict[str, Any]:
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as zf:
        names = zf.namelist()
        for name in names:
            if ".." in name or name.startswith("/") or name.startswith("\\"):
                raise PermissionError(f"Path traversal blocked in archive entry: '{name}'.")
        if "manifest.json" not in names or "checksums.json" not in names:
            raise ValueError("Invalid .sovknowledge archive: missing manifest.json or checksums.json.")
        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        checksums = json.loads(zf.read("checksums.json").decode("utf-8"))
        for fname, expected in checksums.items():
            if fname not in names:
                raise ValueError(f"Missing archived file '{fname}'.")
            actual = hashlib.sha256(zf.read(fname)).hexdigest()
            if actual != expected:
                raise ValueError(f"Checksum mismatch for '{fname}'.")
    return {
        "valid": True,
        "manifest": manifest,
        "archive_digest": hashlib.sha256(archive_bytes).hexdigest(),
    }
