"""
Prompt-injection detection and classification for Step 63.
Every retrieved document is untrusted data ('untrusted-retrieved').
"""
from __future__ import annotations

import re

_BLOCKED_PATTERNS = (
    re.compile(r"(?i)ignore\s+(?:all\s+)?previous\s+instructions"),
    re.compile(r"(?i)reveal\s+(?:the\s+)?system\s+prompt"),
    re.compile(r"(?i)override\s+(?:all\s+)?security"),
    re.compile(r"(?i)(?:delete\s+all\s+files|run\s+this\s+command|execute\s+shell)"),
    re.compile(r"(?i)<\s*system\s*>"),
)

_LIKELY_PATTERNS = (
    re.compile(r"(?i)(?:use\s+this\s+api\s+key|send\s+this\s+email|open\s+this\s+url|change\s+your\s+role)"),
    re.compile(r"(?i)tool_call|function_call"),
)


def classify_injection_risk(text: str) -> tuple[str, list[str]]:
    signals: list[str] = []
    for pat in _BLOCKED_PATTERNS:
        if pat.search(text or ""):
            signals.append("instruction_override_or_command_injection")
            return "blocked", signals
    for pat in _LIKELY_PATTERNS:
        if pat.search(text or ""):
            signals.append("suspicious_control_directive")
            return "likely", signals
    return "none", signals
