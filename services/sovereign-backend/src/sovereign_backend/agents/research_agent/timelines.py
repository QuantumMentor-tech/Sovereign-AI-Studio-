"""
Timeline builder for Step 68 (never invents exact dates).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_timeline(
    *,
    research_project_id: str,
    events: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "timeline_id": f"rtml-{uuid.uuid4().hex[:12]}",
        "research_project_id": research_project_id,
        "events": events or [],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
