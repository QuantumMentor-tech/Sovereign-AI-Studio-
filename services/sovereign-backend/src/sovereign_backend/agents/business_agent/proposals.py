"""
Business proposal and Statement of Work (SOW) policy helpers for Step 67.
"""
from __future__ import annotations

SOW_REVIEW_NOTICE = "Draft for human legal and commercial review."


def apply_sow_notice(content: str) -> str:
    if SOW_REVIEW_NOTICE in content:
        return content
    return f"{SOW_REVIEW_NOTICE}\n\n{content}"
