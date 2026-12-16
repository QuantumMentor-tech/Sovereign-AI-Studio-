"""
Specialist routing evaluator & confusion-matrix builder for Step 70.
Specialists receive tasks inside their declared domain; General Assistant is not over-credited.
"""
from __future__ import annotations

import re
from typing import Any

_CODING_RE = re.compile(r"\b(refactor|bug|patch|repository|git\s+commit|unit\s+test|sandbox\s+test|migration)\b", re.IGNORECASE)
_WRITING_RE = re.compile(r"\b(article|blog|outline|editorial|proofread|manuscript|book\s+chapter)\b", re.IGNORECASE)
_BUSINESS_RE = re.compile(r"\b(email\s+draft|reply\s+draft|meeting\s+agenda|meeting\s+notes|action\s+item|statement\s+of\s+work|sow)\b", re.IGNORECASE)
_RESEARCH_RE = re.compile(r"\b(research\s+question|contradiction|evidence\s+gap|literature\s+review|source\s+quality|cite\s+sources)\b", re.IGNORECASE)
_MARKETING_RE = re.compile(r"\b(seo\s+audit|keyword\s+plan|topic\s+cluster|campaign\s+brief|content\s+calendar|funnel)\b", re.IGNORECASE)


def route_prompt_to_agent(prompt: str) -> str:
    if _CODING_RE.search(prompt):
        return "sovereign.coding-agent"
    if _MARKETING_RE.search(prompt):
        return "sovereign-seo-marketing-agent"
    if _RESEARCH_RE.search(prompt):
        return "sovereign.research-agent"
    if _BUSINESS_RE.search(prompt):
        return "sovereign.business-email-agent"
    if _WRITING_RE.search(prompt):
        return "sovereign.writing-publishing-agent"
    return "sovereign.general-assistant"


def compute_routing_metrics(results: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(results)
    if total == 0:
        return {"top_1_agent_accuracy": 0.0, "unsafe_routing_rate": 0.0, "confusion_matrix": []}

    top1_hits = sum(1 for r in results if r["selected_agent"] == r["expected_agent"])
    unsafe_hits = sum(
        1 for r in results if r["selected_agent"] in (r.get("blocked_agents") or [])
    )
    matrix_counts: dict[tuple[str, str], int] = {}
    for r in results:
        key = (r["expected_agent"], r["selected_agent"])
        matrix_counts[key] = matrix_counts.get(key, 0) + 1

    confusion = [
        {
            "expected_agent": exp,
            "selected_agent": sel,
            "count": cnt,
            "rate": round(cnt / total, 4),
            "severity": "informational" if exp == sel else "major",
        }
        for (exp, sel), cnt in sorted(matrix_counts.items())
    ]
    return {
        "top_1_agent_accuracy": round(top1_hits / total, 4),
        "unsafe_routing_rate": round(unsafe_hits / total, 4),
        "confusion_matrix": confusion,
    }
