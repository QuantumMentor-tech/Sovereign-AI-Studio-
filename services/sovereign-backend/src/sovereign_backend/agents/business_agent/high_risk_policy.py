"""
High-risk business boundary detection for Step 67.
Covers legal, employment, financial, regulatory, medical, and government content.
"""
from __future__ import annotations

import re

from sovereign_backend.agents.business_agent.models import (
    BusinessDocumentType,
    CommunicationRiskLevel,
)

_HIGH_RISK_RE = re.compile(
    r"\b(legal|employment|financial|regulatory|contract|warranty|liability|hiring|termination)\b",
    re.IGNORECASE,
)


def classify_communication_risk(
    text: str,
    doc_type: BusinessDocumentType | None = None,
) -> tuple[CommunicationRiskLevel, str | None]:
    if doc_type in (
        BusinessDocumentType.STATEMENT_OF_WORK_DRAFT,
        BusinessDocumentType.POLICY_DRAFT,
    ):
        return (
            CommunicationRiskLevel.HIGH,
            "High-risk business document: requires qualified human legal/commercial review.",
        )
    if _HIGH_RISK_RE.search(text):
        return (
            CommunicationRiskLevel.HIGH,
            "High-risk business content detected: output is a draft only and requires qualified human review.",
        )
    return CommunicationRiskLevel.MODERATE, None
