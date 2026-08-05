"""
Secret redaction utilities.
Case-insensitive matching. Recursive handling. No exception on unknown type.
"""
from __future__ import annotations

import re
from typing import Any

__all__ = ["redact_value", "redact_dict", "REDACTED"]

REDACTED = "[REDACTED]"

# Keys that should be redacted — case-insensitive substring match
_SENSITIVE_PATTERNS = re.compile(
    r"(authorization|token|secret|password|api_key|apikey|credential|cookie|session)",
    re.IGNORECASE,
)

_MAX_SAFE_LENGTH = 512  # truncate very long non-secret values in logs


def _is_sensitive_key(key: str) -> bool:
    """Return True when the key name suggests a sensitive value."""
    return bool(_SENSITIVE_PATTERNS.search(str(key)))


def redact_value(key: str, value: Any) -> Any:
    """
    Redact a value when its key matches a sensitive pattern.
    Returns the original value when the key is safe.
    Truncates long strings for logging safety.
    """
    if _is_sensitive_key(key):
        return REDACTED
    if isinstance(value, str) and len(value) > _MAX_SAFE_LENGTH:
        return value[:_MAX_SAFE_LENGTH] + "...[truncated]"
    return value


def redact_dict(data: Any, _depth: int = 0) -> Any:
    """
    Recursively redact sensitive keys in a dict or list.
    Limits recursion depth to avoid unbounded processing.
    Returns the input unchanged for non-dict, non-list types.
    """
    if _depth > 8:
        return data

    if isinstance(data, dict):
        return {
            k: (REDACTED if _is_sensitive_key(str(k)) else redact_dict(v, _depth + 1))
            for k, v in data.items()
        }
    if isinstance(data, list):
        return [redact_dict(item, _depth + 1) for item in data]
    return data
