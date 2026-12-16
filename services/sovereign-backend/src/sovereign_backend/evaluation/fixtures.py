"""
Synthetic fixture governance helpers for Step 70 (no production user data or secrets).
"""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone
from typing import Any


def build_synthetic_fixture(name: str, content_tag: str) -> dict[str, Any]:
    return {
        "fixture_id": f"efix-{uuid.uuid4().hex[:12]}",
        "name": name,
        "provenance": "synthetic",
        "license": "internal",
        "sensitivity": "public",
        "fixture_digest": hashlib.sha256(content_tag.encode("utf-8")).hexdigest(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
