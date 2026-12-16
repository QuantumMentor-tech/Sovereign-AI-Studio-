"""
Local-first and policy-gated public-web source discovery for Step 68.
"""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.research_agent.models import (
    SourceCategory,
    SourceState,
)
from sovereign_backend.agents.research_agent.policy import validate_public_https_url
from sovereign_backend.agents.research_agent.source_quality import (
    evaluate_source_quality,
)


def discover_sources(
    *,
    research_project_id: str,
    local_collection_ids: list[str],
    public_urls: list[str],
    allow_browser_research: bool,
    max_sources: int = 50,
) -> list[dict[str, Any]]:
    now = datetime.now(timezone.utc).isoformat()
    discovered: list[dict[str, Any]] = []

    for cid in local_collection_ids:
        if len(discovered) >= max_sources:
            break
        qdims = evaluate_source_quality(SourceCategory.USER_PROVIDED)
        discovered.append(
            {
                "research_source_id": f"rsrc-{uuid.uuid4().hex[:12]}",
                "research_project_id": research_project_id,
                "source_type": "local_knowledge",
                "source_category": SourceCategory.USER_PROVIDED.value,
                "title": f"Local Collection ({cid})",
                "publisher": "Local Knowledge",
                "authors": [],
                "retrieved_at": now,
                "safe_url_display": None,
                "source_revision": "rev-1",
                "quality_dimensions": qdims,
                "freshness_state": "stable",
                "access_state": "available",
                "content_digest": hashlib.sha256(cid.encode("utf-8")).hexdigest(),
                "status": SourceState.VALIDATED.value,
                "warnings": [],
            }
        )

    if public_urls:
        if not allow_browser_research:
            raise PermissionError(
                "Browser research is disabled by default. Enable allow_browser_research explicitly."
            )
        for url in public_urls:
            if len(discovered) >= max_sources:
                break
            validate_public_https_url(url)
            qdims = evaluate_source_quality(SourceCategory.OFFICIAL_PRIMARY)
            discovered.append(
                {
                    "research_source_id": f"rsrc-{uuid.uuid4().hex[:12]}",
                    "research_project_id": research_project_id,
                    "source_type": "public_web",
                    "source_category": SourceCategory.OFFICIAL_PRIMARY.value,
                    "title": f"Public Source ({url[:80]})",
                    "publisher": "Public Web",
                    "authors": [],
                    "retrieved_at": now,
                    "safe_url_display": url[:240],
                    "source_revision": "rev-1",
                    "quality_dimensions": qdims,
                    "freshness_state": "current",
                    "access_state": "available",
                    "content_digest": hashlib.sha256(url.encode("utf-8")).hexdigest(),
                    "status": SourceState.VALIDATED.value,
                    "warnings": [],
                }
            )

    return discovered
