"""
Brand profile builder for Step 69.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.marketing_agent.models import CreateBrandProfileRequest


def build_brand_profile(req: CreateBrandProfileRequest) -> dict[str, Any]:
    return {
        "brand_profile_id": f"mbrand-{uuid.uuid4().hex[:12]}",
        "project_id": req.project_id,
        "name": req.name,
        "mission": req.mission,
        "positioning": req.positioning,
        "value_proposition": req.value_proposition,
        "voice": req.voice,
        "tone": req.tone,
        "approved_claims": req.approved_claims,
        "prohibited_claims": req.prohibited_claims,
        "preferred_terms": [],
        "prohibited_terms": [],
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
