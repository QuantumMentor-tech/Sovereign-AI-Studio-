"""
Research scope bounds for Step 68 (models cannot widen limits).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.research_agent.models import ResearchAgentSettings


def build_research_scope(
    *,
    research_project_id: str,
    settings: ResearchAgentSettings,
) -> dict[str, Any]:
    return {
        "scope_id": f"rscope-{uuid.uuid4().hex[:12]}",
        "research_project_id": research_project_id,
        "topics": [],
        "excluded_topics": [],
        "language": "en",
        "maximum_sources": settings.max_sources,
        "maximum_pages_per_domain": settings.max_pages_per_domain,
        "maximum_retrieval_minutes": 20,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
