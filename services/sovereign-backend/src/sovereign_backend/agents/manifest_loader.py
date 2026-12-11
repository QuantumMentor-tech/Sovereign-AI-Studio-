"""
Static manifest loader (Step 46).
Loads ONLY from fixed package resources (`agents/manifests/{agents,skills}`).
Rejects symlinks, non-.json extensions, oversized files (>256 KiB), duplicate IDs,
and invalid JSON. Never imports code or scans user directories.
"""
from __future__ import annotations

import json
from pathlib import Path

from sovereign_backend.agents.models import MAX_MANIFEST_BYTES

_DEFAULT_MANIFESTS_DIR = Path(__file__).resolve().parent / "manifests"


def load_json_manifests_from_dir(directory: Path, *, id_field: str) -> list[dict[str, object]]:
    if not directory.exists() or not directory.is_dir():
        raise FileNotFoundError(f"Manifest directory missing: {directory}")
    if directory.is_symlink():
        raise ValueError(f"Symlink manifest directory rejected: {directory}")

    seen_ids: set[str] = set()
    loaded: list[dict[str, object]] = []

    for entry in sorted(directory.iterdir(), key=lambda p: p.name):
        if entry.is_symlink():
            raise ValueError(f"Symlink manifest file rejected: {entry.name}")
        if entry.is_dir():
            continue
        if entry.suffix.lower() != ".json":
            raise ValueError(f"Unsupported manifest file extension: {entry.name}")
        size = entry.stat().st_size
        if size > MAX_MANIFEST_BYTES:
            raise ValueError(f"Manifest file '{entry.name}' exceeds {MAX_MANIFEST_BYTES} bytes.")

        raw_text = entry.read_text(encoding="utf-8")
        data = json.loads(raw_text)
        if not isinstance(data, dict):
            raise ValueError(f"Manifest '{entry.name}' must be a JSON object.")
        item_id = str(data.get(id_field, ""))
        if not item_id:
            raise ValueError(f"Manifest '{entry.name}' missing '{id_field}'.")
        if item_id in seen_ids:
            raise ValueError(f"Duplicate {id_field} '{item_id}' in '{entry.name}'.")
        seen_ids.add(item_id)
        loaded.append(data)

    return loaded


def load_builtin_manifests(
    manifests_root: Path | None = None,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    root = manifests_root or _DEFAULT_MANIFESTS_DIR
    agents = load_json_manifests_from_dir(root / "agents", id_field="agent_id")
    skills = load_json_manifests_from_dir(root / "skills", id_field="skill_id")
    return agents, skills
