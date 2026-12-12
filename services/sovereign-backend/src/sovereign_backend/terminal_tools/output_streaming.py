"""
Bounded output streaming, UTF-8 normalization, and secret redaction for Step 53.
"""
from __future__ import annotations

import re

from sovereign_backend.terminal_tools.ansi_sanitizer import sanitize_terminal_text
from sovereign_backend.terminal_tools.models import (
    MAX_RETAINED_STDERR_BYTES,
    MAX_RETAINED_STDOUT_BYTES,
)

_SECRET_RE = re.compile(r"(sk-[A-Za-z0-9]{16,}|AIza[0-9A-Za-z\-_]{16,}|Bearer\s+[A-Za-z0-9\-._~+/]+=*)")


def normalize_and_bound_output(raw_bytes: bytes, *, stream: str) -> tuple[str, int, bool]:
    """Decode UTF-8 safely, strip dangerous ANSI, redact secrets, and bound retained bytes."""
    decoded = raw_bytes.decode("utf-8", errors="replace")
    sanitized = sanitize_terminal_text(decoded)
    sanitized = _SECRET_RE.sub("[REDACTED]", sanitized)
    limit = MAX_RETAINED_STDERR_BYTES if stream == "stderr" else MAX_RETAINED_STDOUT_BYTES
    encoded = sanitized.encode("utf-8")
    truncated = len(encoded) > limit
    if truncated:
        sanitized = encoded[:limit].decode("utf-8", errors="ignore")
        encoded = sanitized.encode("utf-8")
    return sanitized, len(encoded), truncated
