"""
Deterministic canonical JSON SHA-256 checksum calculation for tool manifests.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def canonical_manifest_json(manifest: dict[str, Any]) -> str:
    return json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def compute_manifest_checksum(manifest: dict[str, Any]) -> str:
    canonical = canonical_manifest_json(manifest)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
