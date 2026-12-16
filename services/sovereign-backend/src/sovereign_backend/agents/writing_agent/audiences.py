"""
Audience profile helpers for Step 66: Sovereign Writing and Publishing Agent.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_audience_profile(
    *,
    name: str,
    expertise_level: str = "general",
    reading_level: str = "accessible",
    language: str = "en",
) -> dict[str, Any]:
    return {
        "audience_profile_id": f"waud-{uuid.uuid4().hex[:12]}",
        "name": name,
        "expertise_level": expertise_level,
        "reading_level": reading_level,
        "language": language,
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
