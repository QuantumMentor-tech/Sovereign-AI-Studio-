"""
Quotation verification for Step 68 (must match accepted source text).
"""
from __future__ import annotations


def verify_quotation(quote: str, accepted_evidence_texts: list[str]) -> bool:
    if not quote.strip():
        return False
    return any(quote in t for t in accepted_evidence_texts)
