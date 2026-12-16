"""
Reply-draft helper for Step 67 (local-only, no mailbox send).
"""
from __future__ import annotations


def format_reply_subject(original_subject: str) -> str:
    if original_subject.lower().startswith("re:"):
        return original_subject
    return f"Re: {original_subject}"
