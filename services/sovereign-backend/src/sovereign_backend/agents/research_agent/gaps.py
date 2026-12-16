"""
Evidence-gap identification for Step 68.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_evidence_gap(
    *,
    research_project_id: str,
    question: str,
    required_evidence: str,
    reason: str,
) -> dict[str, Any]:
    return {
        "research_gap_id": f"rgap-{uuid.uuid4().hex[:12]}",
        "research_project_id": research_project_id,
        "question": question,
        "required_evidence": required_evidence,
        "reason": reason,
        "impact": "moderate",
        "recommended_next_step": "Gather additional accepted primary sources.",
        "status": "open",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
