"""
Multi-dimensional source quality evaluation for Step 68 (no single opaque trust score).
"""
from __future__ import annotations

from sovereign_backend.agents.research_agent.models import SourceCategory


def evaluate_source_quality(category: SourceCategory) -> dict[str, str]:
    base = "strong" if category in (
        SourceCategory.OFFICIAL_PRIMARY,
        SourceCategory.PEER_REVIEWED,
        SourceCategory.STANDARDS_BODY,
        SourceCategory.GOVERNMENT,
    ) else "acceptable"
    return {
        "authority": base,
        "primary_or_secondary": "strong" if "primary" in category.value else "acceptable",
        "methodology": "acceptable",
        "transparency": "acceptable",
        "evidence_quality": base,
        "date": "acceptable",
        "scope_fit": "acceptable",
        "bias_risk": "acceptable",
        "conflict_of_interest": "unknown",
        "corroboration": "unknown",
        "accessibility": "strong",
        "stability": "acceptable",
    }
