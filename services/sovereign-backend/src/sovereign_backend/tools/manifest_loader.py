"""
Static built-in tool manifest loader for Step 51.
Rejects symlinks, unknown extensions, and oversized files. Never scans user directories.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sovereign_backend.tools.models import MAX_MANIFEST_FILE_BYTES

BUILTIN_MANIFESTS_DIR = Path(__file__).resolve().parent / "manifests"


class ManifestLoadError(ValueError):
    """Raised when a static tool manifest file violates loading constraints."""


def load_static_manifests(root_dir: Path | None = None) -> list[dict[str, Any]]:
    base = root_dir or BUILTIN_MANIFESTS_DIR
    if not base.exists() or not base.is_dir():
        return []

    manifests: list[dict[str, Any]] = []
    for path in sorted(base.rglob("*")):
        if path.is_symlink():
            raise ManifestLoadError(f"Symbolic link manifest rejected: {path.name}")
        if path.is_dir():
            continue
        if path.suffix.lower() != ".json":
            raise ManifestLoadError(f"Unsupported manifest extension: {path.name}")
        size = path.stat().st_size
        if size > MAX_MANIFEST_FILE_BYTES:
            raise ManifestLoadError(f"Manifest '{path.name}' exceeds 128 KiB limit ({size} bytes).")
        raw = path.read_text(encoding="utf-8")
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ManifestLoadError(f"Invalid JSON in manifest '{path.name}': {exc}") from exc
        if not isinstance(parsed, dict):
            raise ManifestLoadError(f"Manifest '{path.name}' root must be a JSON object.")
        manifests.append(parsed)
    return manifests
