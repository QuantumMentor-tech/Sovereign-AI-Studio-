"""
Deterministic SHA-256 manifest checksums (Step 46).
"""
from __future__ import annotations

import hashlib
import json


def compute_manifest_checksum(manifest: dict[str, object]) -> str:
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
