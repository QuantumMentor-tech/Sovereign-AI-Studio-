"""
Evidence-first research synthesis for Step 68.
Distinguishes facts, interpretations, contradictions, and gaps.
"""
from __future__ import annotations

from typing import Any


def synthesize_findings(
    *,
    objective: str,
    accepted_sources: list[dict[str, Any]],
    claims: list[dict[str, Any]],
    contradictions: list[dict[str, Any]],
    gaps: list[dict[str, Any]],
    citations: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "research_objective": objective,
        "source_count": len(accepted_sources),
        "key_findings": [c["claim_text"] for c in claims],
        "contradictions": contradictions,
        "gaps": gaps,
        "limitations": (
            ["No accepted sources available; conclusions remain uncertain."]
            if not accepted_sources
            else []
        ),
        "citations": citations,
        "conclusion": (
            f"Synthesized {len(claims)} claim(s) from {len(accepted_sources)} accepted source(s) "
            f"with {len(contradictions)} contradiction(s) and {len(gaps)} gap(s)."
        ),
    }
