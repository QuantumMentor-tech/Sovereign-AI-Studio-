"""
Payment-reminder draft helper for Step 67 (no payment execution or legal threats).
"""
from __future__ import annotations


def check_payment_reminder_boundaries(body: str) -> list[str]:
    warnings: list[str] = []
    lower = body.lower()
    if "lawsuit" in lower or "legal action" in lower:
        warnings.append("Payment reminder mentions legal action; qualified human review required.")
    return warnings
