"""
Customer-support draft helper for Step 67 (no account access, refund promise, or send).
"""
from __future__ import annotations


def check_support_boundaries(body: str) -> list[str]:
    warnings: list[str] = []
    lower = body.lower()
    if "refund" in lower or "credit" in lower:
        warnings.append("Customer support draft mentions refund/credit; human authorization required.")
    return warnings
