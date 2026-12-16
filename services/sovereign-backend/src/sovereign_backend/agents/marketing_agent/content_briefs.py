"""
Content-brief builder for Step 69.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.marketing_agent.models import CreateContentBriefRequest


def build_content_brief(req: CreateContentBriefRequest) -> dict[str, Any]:
    return {
        "content_brief_id": f"mcb-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "title": req.title,
        "primary_intent": req.primary_intent.value,
        "primary_topic": req.primary_topic,
        "outline": req.outline or ["Introduction", "Core Guide", "Next Steps"],
        "target_length": req.target_length,
        "risk": "low",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
