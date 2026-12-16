"""
Ambiguity detection and clarification question generation for Step 64.
"""
from __future__ import annotations

import re

_VAGUE_PATTERNS = re.compile(
    r"^\s*(help|fix\s+it|do\s+the\s+thing|handle\s+this|make\s+it\s+better|continue|what\s+next)\s*[?.!]*\s*$",
    re.IGNORECASE,
)


def needs_clarification(prompt: str) -> bool:
    stripped = prompt.strip()
    if len(stripped.split()) <= 2 and "?" not in stripped:
        return True
    if _VAGUE_PATTERNS.match(stripped):
        return True
    return False


def build_clarification_questions(prompt: str) -> list[str]:
    return [
        "What specific outcome or deliverable would you like me to produce?",
        "Should I use only general knowledge, or include approved session/project context or local knowledge collections?",
        "Are there any constraints, target formats, or safety boundaries I should follow?",
    ]
