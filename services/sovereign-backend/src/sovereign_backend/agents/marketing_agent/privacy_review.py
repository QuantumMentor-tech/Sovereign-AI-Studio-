"""
Privacy & consent review helper for Step 69 (never deploys tracking).
"""
from __future__ import annotations


def review_marketing_privacy(text: str) -> list[str]:
    warnings: list[str] = []
    lower = text.lower()
    if "tracking pixel" in lower or "cookie" in lower:
        warnings.append("Tracking or cookie reference detected; explicit user consent is required.")
    return warnings
