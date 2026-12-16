"""
Standard Operating Procedure (SOP) draft helper for Step 67.
"""
from __future__ import annotations


def format_sop_draft(title: str, steps: list[str]) -> str:
    body = "\n".join(f"{i+1}. {s}" for i, s in enumerate(steps)) if steps else "1. Define procedure steps."
    return f"# SOP: {title}\n\n{body}\n"
