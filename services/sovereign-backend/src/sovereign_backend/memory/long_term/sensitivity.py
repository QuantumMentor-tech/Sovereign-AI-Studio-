"""
Sensitivity, credential, private-path, and hidden-reasoning filter for Step 59.
Reuses Step 58 scan_memory_text and enforces Step 59 long-term memory rules.
"""
from __future__ import annotations

import re

from sovereign_backend.memory.long_term.models import SENSITIVITY_CATEGORIES
from sovereign_backend.memory.sensitivity import MemorySensitivityError, scan_memory_text

_RECOVERY_CODE_PATTERN = re.compile(
    r"(?i)(?:recovery[_ -]?code|backup[_ -]?code|seed[_ -]?phrase|mnemonic)\s*[:=]\s*\S+"
)
_PROHIBITED_SENSITIVE_PATTERN = re.compile(
    r"(?i)(?:ssn|social security number|credit card|cvv|biometric[_ ]template)\s*[:=]\s*\S+"
)


class LongTermMemorySensitivityError(MemorySensitivityError):
    """Raised when Step 59 sensitivity rules block content from long-term memory."""


def scan_long_term_memory_text(
    title: str,
    statement: str,
    *,
    requested_sensitivity: str | None = None,
    requested_eligibility: str | None = None,
) -> tuple[str, str]:
    """
    Validates text against credentials, private paths, hidden reasoning, and recovery codes.
    Returns (validated_sensitivity_category, validated_context_eligibility).
    """
    combined = f"{title}\n{statement}"
    _, reasons = scan_memory_text(combined)
    if _RECOVERY_CODE_PATTERN.search(combined):
        reasons.append("recovery_code_blocked")
    if _PROHIBITED_SENSITIVE_PATTERN.search(combined):
        reasons.append("prohibited_sensitive_profile_blocked")

    if reasons:
        raise LongTermMemorySensitivityError(
            f"Long-term memory blocked by sensitivity policy: {', '.join(sorted(set(reasons)))}."
        )

    sensitivity = (requested_sensitivity or "internal").strip().lower()
    if sensitivity not in SENSITIVITY_CATEGORIES:
        raise ValueError(f"Unsupported sensitivity_category '{sensitivity}'.")

    eligibility = (requested_eligibility or "").strip().lower()
    if sensitivity == "restricted":
        if eligibility == "automatic":
            raise LongTermMemorySensitivityError(
                "Restricted long-term memories cannot use automatic context eligibility."
            )
        return sensitivity, eligibility or "never"

    if sensitivity in {"personal", "confidential"}:
        if not eligibility:
            return sensitivity, "manual-only"
        return sensitivity, eligibility

    return sensitivity, eligibility or "automatic"
