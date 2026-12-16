"""
Forward-draft helper for Step 67 (removes unsafe active HTML).
"""
from __future__ import annotations


def format_forward_subject(original_subject: str) -> str:
    if original_subject.lower().startswith("fwd:"):
        return original_subject
    return f"Fwd: {original_subject}"
