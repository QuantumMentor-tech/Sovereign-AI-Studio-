"""
Claim verification mapping for Step 68.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.research_agent.models import ClaimSupportState


def build_claim_record(
    *,
    research_project_id: str,
    claim_text: str,
    accepted_evidence_ids: list[str],
    has_contradiction: bool = False,
) -> dict[str, Any]:
    if has_contradiction:
        state = ClaimSupportState.CONTRADICTED
    elif accepted_evidence_ids:
        state = ClaimSupportState.SUPPORTED
    else:
        state = ClaimSupportState.UNSUPPORTED
    return {
        "research_claim_id": f"rclm-{uuid.uuid4().hex[:12]}",
        "research_project_id": research_project_id,
        "claim_text": claim_text,
        "claim_type": "factual",
        "importance": "medium",
        "support_state": state.value,
        "confidence": 0.85 if state == ClaimSupportState.SUPPORTED else 0.3,
        "freshness_state": "stable",
        "status": "reviewed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
