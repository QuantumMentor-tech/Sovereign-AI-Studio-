"""
Sensitivity, credential, private-path, and hidden-reasoning filter for Step 58.
"""
from __future__ import annotations

import re

from sovereign_backend.memory.models import ALLOWED_MEMORY_TYPES, FORBIDDEN_MEMORY_TYPES


class MemorySensitivityError(PermissionError):
    """Raised when credential-like, private-path, or forbidden-type memory is attempted."""


_CREDENTIAL_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----"),
    re.compile(r"(?i)(?:password|passwd|api[_-]?key|secret[_-]?token|cookie)\s*[:=]\s*\S+"),
)

_PRIVATE_PATH_PATTERN = re.compile(
    r"(?:[A-Za-z]:\\(?:Users|Windows|Program Files)\\\S+|/(?:Users|home|etc|var)/\S+)"
)

_HIDDEN_REASONING_PATTERN = re.compile(r"(?i)(?:<think>|</think>|chain[_ -]?of[_ -]?thought|reasoning_content)")


def validate_memory_type(memory_type: str) -> str:
    clean = (memory_type or "").strip().lower()
    if clean in FORBIDDEN_MEMORY_TYPES:
        raise MemorySensitivityError(f"Memory type '{clean}' is strictly prohibited in Step 58.")
    if clean not in ALLOWED_MEMORY_TYPES:
        raise ValueError(f"Unsupported memory_type '{clean}'.")
    return clean


def scan_memory_text(text: str) -> tuple[str, list[str]]:
    """
    Returns (sensitivity_category, blocking_reasons).
    Any credential-like or hidden-reasoning content is blocked immediately.
    Private filesystem paths are blocked from raw storage.
    """
    reasons: list[str] = []
    for pat in _CREDENTIAL_PATTERNS:
        if pat.search(text):
            reasons.append("credential_like_content_blocked")
            break
    if _HIDDEN_REASONING_PATTERN.search(text):
        reasons.append("hidden_reasoning_blocked")
    if _PRIVATE_PATH_PATTERN.search(text):
        reasons.append("private_filesystem_path_blocked")

    if reasons:
        return "credential-like", reasons
    return "internal", []
