"""
Secret redaction — Step 24 (updated).
Case-insensitive key matching + active-token string scanning.
Applied before in-memory retention, file serialization, and IPC forwarding.
"""
from __future__ import annotations
import re
import threading
from typing import Any

__all__ = ["redact_value", "redact_dict", "redact_string", "register_active_token", "REDACTED"]

REDACTED = "[REDACTED]"
_MAX_SAFE_LENGTH = 512

_SENSITIVE_KEYS = re.compile(
    r"(authorization|token|secret|password|api_key|apikey|credential|cookie|session)",
    re.IGNORECASE,
)

# Thread-safe registry of active tokens for string-level scanning
_token_lock = threading.Lock()
_active_tokens: list[str] = []


def register_active_token(token: str) -> None:
    """Register an active token for string-level scanning. Call on backend startup."""
    if not token or len(token) < 16:
        return
    with _token_lock:
        if token not in _active_tokens:
            _active_tokens.append(token)
        # Keep bounded
        if len(_active_tokens) > 8:
            _active_tokens.pop(0)


def clear_active_tokens() -> None:
    """Remove all registered tokens (call on backend shutdown)."""
    with _token_lock:
        _active_tokens.clear()


def _is_sensitive_key(key: str) -> bool:
    return bool(_SENSITIVE_KEYS.search(str(key)))


def redact_string(value: str) -> str:
    """Scan a string for active tokens and redact them."""
    with _token_lock:
        tokens = list(_active_tokens)
    for tok in tokens:
        if tok in value:
            value = value.replace(tok, REDACTED)
    if len(value) > _MAX_SAFE_LENGTH:
        value = value[:_MAX_SAFE_LENGTH] + "...[truncated]"
    return value


def redact_value(key: str, value: Any) -> Any:
    if _is_sensitive_key(key):
        return REDACTED
    if isinstance(value, str):
        return redact_string(value)
    return value


def redact_dict(data: Any, _depth: int = 0) -> Any:
    if _depth > 8:
        return data
    if isinstance(data, dict):
        return {
            k: (REDACTED if _is_sensitive_key(str(k)) else redact_dict(v, _depth + 1))
            for k, v in data.items()
        }
    if isinstance(data, list):
        return [redact_dict(item, _depth + 1) for item in data]
    if isinstance(data, str):
        return redact_string(data)
    return data
