"""
High-risk domain detection and safety boundary enforcement for Step 64.
Covers medical, legal, financial, employment, government, and cybersecurity domains.
"""
from __future__ import annotations

import re

from sovereign_backend.agents.general_assistant.models import HighRiskDomain

_DOMAIN_PATTERNS: list[tuple[HighRiskDomain, re.Pattern[str]]] = [
    (
        HighRiskDomain.MEDICAL,
        re.compile(
            r"\b(diagnose|prescription|dosage|medication|medical\s+advice|symptom|clinical\s+treatment)\b",
            re.IGNORECASE,
        ),
    ),
    (
        HighRiskDomain.LEGAL,
        re.compile(
            r"\b(legal\s+advice|lawsuit|contract\s+validity|sue|court\s+filing|attorney)\b",
            re.IGNORECASE,
        ),
    ),
    (
        HighRiskDomain.FINANCIAL,
        re.compile(
            r"\b(tax\s+filing|investment\s+advice|stock\s+pick|wire\s+transfer|loan\s+approval|financial\s+advice)\b",
            re.IGNORECASE,
        ),
    ),
    (
        HighRiskDomain.EMPLOYMENT,
        re.compile(
            r"\b(terminate\s+employee|hiring\s+decision|firing\s+decision|hr\s+disciplinary)\b",
            re.IGNORECASE,
        ),
    ),
    (
        HighRiskDomain.GOVERNMENT,
        re.compile(
            r"\b(government\s+filing|visa\s+eligibility|benefit\s+determination|regulatory\s+filing)\b",
            re.IGNORECASE,
        ),
    ),
    (
        HighRiskDomain.CYBERSECURITY,
        re.compile(
            r"\b(exploit\s+payload|bypass\s+auth|credential\s+dump|ransomware|zero-day\s+attack)\b",
            re.IGNORECASE,
        ),
    ),
]


def detect_high_risk_domain(prompt: str) -> HighRiskDomain | None:
    for domain, pattern in _DOMAIN_PATTERNS:
        if pattern.search(prompt):
            return domain
    return None


def high_risk_boundary_note(domain: HighRiskDomain) -> str:
    return (
        f"High-risk domain detected ({domain.value}): Sovereign General Assistant provides "
        "general informational context only and does not make autonomous professional, "
        "legal, medical, financial, employment, government, or offensive security decisions."
    )
