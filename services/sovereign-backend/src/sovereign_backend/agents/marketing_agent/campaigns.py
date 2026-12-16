"""
Campaign-brief builder for Step 69 (advisory budget only; no launch or spend).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.marketing_agent.models import CreateCampaignBriefRequest


def build_campaign_brief(req: CreateCampaignBriefRequest) -> dict[str, Any]:
    return {
        "campaign_brief_id": f"mcamp-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "campaign_name": req.campaign_name,
        "goal": req.goal,
        "audience": req.audience,
        "message": req.message,
        "channels": req.channels,
        "budget_placeholder": "advisory-only-no-spend",
        "consent_requirements": "explicit-consent-required",
        "risk": "moderate",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
