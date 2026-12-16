"""
Decision memo helper for Step 67.
"""
from __future__ import annotations


def format_decision_memo(title: str, options: list[str]) -> str:
    opts = "\n".join(f"- {o}" for o in options) if options else "- Option A (pending)"
    return f"# Decision Memo: {title}\n\n## Options\n{opts}\n"
