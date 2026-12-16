"""
Query plan helpers for Step 68 (never includes credentials or private paths).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_query_plan(
    *,
    research_project_id: str,
    query: str,
    purpose: str = "Fill local evidence gap",
) -> dict[str, Any]:
    return {
        "query_plan_id": f"rqplan-{uuid.uuid4().hex[:12]}",
        "research_project_id": research_project_id,
        "query": query[:300],
        "purpose": purpose,
        "source_category_target": "official-primary",
        "domain_allowlist": [],
        "domain_blocklist": [],
        "maximum_results": 10,
        "status": "pending",
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
