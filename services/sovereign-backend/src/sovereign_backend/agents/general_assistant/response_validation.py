"""
Outbound response validation for Step 64.
Blocks credential leaks, private local paths, and hidden reasoning tags.
"""
from __future__ import annotations

import re

_CREDENTIAL_RE = re.compile(
    r"(sk-[A-Za-z0-9]{16,}|AIza[0-9A-Za-z\-_]{20,}|ghp_[A-Za-z0-9]{20,}|BEGIN\s+PRIVATE\s+KEY)",
    re.IGNORECASE,
)
_PRIVATE_PATH_RE = re.compile(
    r"([A-Za-z]:\\Users\\[^\s]+|/Users/[^\s]+|/home/[^\s]+)",
    re.IGNORECASE,
)
_HIDDEN_REASONING_RE = re.compile(
    r"(<\s*/?\s*think\s*>|<\s*/?\s*reasoning\s*>)",
    re.IGNORECASE,
)


def validate_assistant_output(text: str) -> tuple[bool, list[str], str]:
    """
    Validate and sanitize assistant output.
    Returns (passed, issues, sanitized_text).
    """
    issues: list[str] = []
    sanitized = text

    if _CREDENTIAL_RE.search(sanitized):
        issues.append("credential_pattern_detected")
        sanitized = _CREDENTIAL_RE.sub("[REDACTED_CREDENTIAL]", sanitized)

    if _PRIVATE_PATH_RE.search(sanitized):
        issues.append("private_local_path_detected")
        sanitized = _PRIVATE_PATH_RE.sub("[REDACTED_PATH]", sanitized)

    if _HIDDEN_REASONING_RE.search(sanitized):
        issues.append("hidden_reasoning_tag_detected")
        sanitized = _HIDDEN_REASONING_RE.sub("", sanitized).strip()

    return (len(issues) == 0, issues, sanitized)
