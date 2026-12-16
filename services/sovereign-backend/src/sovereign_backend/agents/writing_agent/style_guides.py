"""
Versioned style-guide helpers for Step 66: Sovereign Writing and Publishing Agent.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_style_guide(
    *,
    name: str,
    scope: str = "writing-project",
    tone: str = "professional",
    citation_style: str = "inline-source-labels",
) -> dict[str, Any]:
    return {
        "style_guide_id": f"wsg-{uuid.uuid4().hex[:12]}",
        "name": name,
        "scope": scope,
        "tone": tone,
        "citation_style": citation_style,
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
