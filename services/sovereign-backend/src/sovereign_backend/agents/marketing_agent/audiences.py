"""
Marketing audience profile builder for Step 69 (blocks sensitive/discriminatory targeting).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.marketing_agent.models import CreateMarketingAudienceRequest


def build_marketing_audience(req: CreateMarketingAudienceRequest) -> dict[str, Any]:
    return {
        "marketing_audience_id": f"maud-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "name": req.name,
        "role": req.role,
        "needs": req.needs,
        "pain_points": [],
        "goals": [],
        "channels": req.channels,
        "region": req.region,
        "language": req.language,
        "consent_boundaries": "explicit_opt_in_only",
        "sensitive_targeting_state": "blocked",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
