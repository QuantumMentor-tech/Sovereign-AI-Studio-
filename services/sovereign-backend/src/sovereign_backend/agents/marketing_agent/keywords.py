"""
Keyword plan builder for Step 69 (honest confidence labels, no fabricated search volumes).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.marketing_agent.models import CreateKeywordPlanRequest


def build_keyword_plan(req: CreateKeywordPlanRequest) -> dict[str, Any]:
    return {
        "keyword_plan_id": f"mkwp-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "primary_topics": req.primary_topics,
        "keywords": req.keywords,
        "intent": req.intent.value,
        "confidence": req.confidence.value,
        "risk": "low",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
