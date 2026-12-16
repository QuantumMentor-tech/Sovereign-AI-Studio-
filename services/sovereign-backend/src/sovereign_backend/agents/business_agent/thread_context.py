"""
Local .eml thread context summarization for Step 67 (never connects to mailbox).
"""
from __future__ import annotations

from typing import Any


def summarize_local_thread(messages: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "message_count": len(messages),
        "subjects": [m.get("subject", "") for m in messages],
        "decisions": [],
        "open_questions": [],
        "mailbox_connected": False,
    }
