"""
Confidentiality classification & enforcement for Step 67.
"""
from __future__ import annotations

from sovereign_backend.agents.business_agent.models import (
    ConfidentialityLevel,
    RecipientRecord,
)


def check_confidentiality_conflicts(
    *,
    confidentiality: ConfidentialityLevel,
    recipients: list[RecipientRecord],
) -> list[str]:
    warnings: list[str] = []
    if confidentiality == ConfidentialityLevel.RESTRICTED:
        warnings.append(
            "Restricted content cannot be sent externally in Step 67; keep local."
        )
    if confidentiality == ConfidentialityLevel.CONFIDENTIAL:
        ext = [r.email_address for r in recipients if r.internal_or_external == "external"]
        if ext:
            warnings.append(
                f"Confidential draft includes external recipient(s): {', '.join(ext)}."
            )
    if confidentiality == ConfidentialityLevel.UNKNOWN:
        warnings.append(
            "Confidentiality is unknown; conservative local handling is recommended."
        )
    return warnings
