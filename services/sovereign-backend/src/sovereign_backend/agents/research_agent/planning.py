"""
Research plan builder for Step 68 (local knowledge first, human approval required).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_research_plan(
    *,
    research_project_id: str,
    local_first: bool = True,
    steps: list[str] | None = None,
) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    default_steps = steps or [
        "1. Search explicitly selected local knowledge collections and project memory.",
        "2. Identify evidence gaps requiring approved public-web sources.",
        "3. Evaluate source quality dimensions and accept/reject sources.",
        "4. Extract bounded evidence, verify claims, and surface contradictions.",
        "5. Synthesize citation-validated report for human review.",
    ]
    return {
        "plan_id": f"rplan-{uuid.uuid4().hex[:12]}",
        "research_project_id": research_project_id,
        "local_first": local_first,
        "steps": default_steps,
        "status": "awaiting-plan-approval",
        "approved_at": None,
        "revision": 1,
        "created_at": now,
        "updated_at": now,
    }
