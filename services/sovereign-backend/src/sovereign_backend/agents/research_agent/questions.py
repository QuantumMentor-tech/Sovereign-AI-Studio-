"""
Research question contract builder for Step 68.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.research_agent.models import FreshnessRequirement


def build_research_question(
    *,
    research_project_id: str,
    question: str,
    question_type: str,
    freshness: FreshnessRequirement,
) -> dict[str, Any]:
    return {
        "research_question_id": f"rq-{uuid.uuid4().hex[:12]}",
        "research_project_id": research_project_id,
        "question": question,
        "question_type": question_type,
        "scope_summary": "Local-first bounded research scope",
        "freshness_requirement": freshness.value,
        "status": "draft",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
