"""
Content-calendar builder for Step 69 (no external calendar events or publishing).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.marketing_agent.models import CreateContentCalendarRequest


def build_content_calendar(req: CreateContentCalendarRequest) -> dict[str, Any]:
    return {
        "content_calendar_id": f"mcal-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "period": req.period,
        "channels": req.channels,
        "entries": req.entries,
        "status": "draft",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
