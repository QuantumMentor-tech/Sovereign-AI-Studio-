"""
Search-intent classification helper for Step 69.
"""
from __future__ import annotations

from sovereign_backend.agents.marketing_agent.models import SearchIntent


def classify_search_intent(keyword: str) -> SearchIntent:
    lower = keyword.lower()
    if any(k in lower for k in ("buy", "pricing", "download", "order")):
        return SearchIntent.TRANSACTIONAL
    if any(k in lower for k in ("best", "vs", "compare", "review")):
        return SearchIntent.COMMERCIAL_INVESTIGATION
    if any(k in lower for k in ("near me", "in ", "local")):
        return SearchIntent.LOCAL
    return SearchIntent.INFORMATIONAL
