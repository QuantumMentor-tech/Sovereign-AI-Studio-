"""
Bounded output validation for Step 49.
"""
from __future__ import annotations

import hashlib
import re

from sovereign_backend.execution.models import MAX_OUTPUT_BYTES

_SECRET_PATTERN = re.compile(r"(sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z\-_]{20,})")


class OutputValidationError(ValueError):
    """Raised when an execution step output violates bounds or safety rules."""


def validate_step_output(content_text: str) -> tuple[str, int, str]:
    """Validate and sanitize step output; return (text, byte_size, sha256)."""
    if not isinstance(content_text, str) or not content_text.strip():
        raise OutputValidationError("Step output cannot be empty.")

    sanitized = _SECRET_PATTERN.sub("[REDACTED_CREDENTIAL]", content_text)
    encoded = sanitized.encode("utf-8")
    byte_size = len(encoded)
    if byte_size > MAX_OUTPUT_BYTES:
        raise OutputValidationError(
            f"Step output size ({byte_size} bytes) exceeds 512 KiB limit ({MAX_OUTPUT_BYTES} bytes)."
        )
    digest = hashlib.sha256(encoded).hexdigest()
    return sanitized, byte_size, digest
