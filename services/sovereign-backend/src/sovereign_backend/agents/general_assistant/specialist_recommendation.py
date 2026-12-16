"""
Future specialist-agent recommendation logic for Step 64.
Recommends future specialists honestly and marks them unavailable (never impersonates them).
"""
from __future__ import annotations

import re

from sovereign_backend.agents.general_assistant.models import SpecialistRecommendation

_SPECIALIST_RULES: list[tuple[re.Pattern[str], str, str, str, str]] = [
    (
        re.compile(
            r"\b(refactor\s+codebase|implement\s+pull\s+request|fix\s+compiler\s+error|coding\s+agent)\b",
            re.IGNORECASE,
        ),
        "sovereign.coding-agent",
        "Sovereign Coding Agent",
        "Step 65",
        "Multi-file code implementation and repository refactoring belong to the future Sovereign Coding Agent.",
    ),
    (
        re.compile(
            r"\b(publish\s+book|editorial\s+manuscript|writing\s+and\s+publishing\s+agent)\b",
            re.IGNORECASE,
        ),
        "sovereign.writing-publishing-agent",
        "Sovereign Writing & Publishing Agent",
        "Phase 11",
        "Long-form editorial publishing workflows belong to the future Sovereign Writing & Publishing Agent.",
    ),
    (
        re.compile(
            r"\b(manage\s+inbox|business\s+email\s+campaign|business\s+and\s+email\s+agent)\b",
            re.IGNORECASE,
        ),
        "sovereign.business-email-agent",
        "Sovereign Business & Email Agent",
        "Phase 11",
        "Business email workflow automation belongs to the future Sovereign Business & Email Agent.",
    ),
    (
        re.compile(
            r"\b(deep\s+literature\s+review|multi-source\s+research\s+agent|systematic\s+research\s+report)\b",
            re.IGNORECASE,
        ),
        "sovereign.research-agent",
        "Sovereign Research Agent",
        "Phase 11",
        "Deep autonomous research synthesis belongs to the future Sovereign Research Agent.",
    ),
    (
        re.compile(
            r"\b(seo\s+audit|keyword\s+ranking\s+campaign|digital\s+marketing\s+agent)\b",
            re.IGNORECASE,
        ),
        "sovereign.seo-marketing-agent",
        "Sovereign SEO & Digital Marketing Agent",
        "Phase 11",
        "SEO and digital marketing campaigns belong to the future Sovereign SEO & Digital Marketing Agent.",
    ),
]


def recommend_specialist(prompt: str) -> SpecialistRecommendation | None:
    for pattern, sid, name, step, reason in _SPECIALIST_RULES:
        if pattern.search(prompt):
            return SpecialistRecommendation(
                specialist_id=sid,
                display_name=name,
                available=False,
                planned_step=step,
                reason=reason,
            )
    return None
