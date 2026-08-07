"""
Correlation ID support — Step 24.
X-Correlation-ID propagation. UUID v4 validation. Request/correlation relationship.
"""
from __future__ import annotations
import re
import uuid

__all__ = [
    "CORRELATION_ID_HEADER",
    "generate_correlation_id",
    "sanitize_correlation_id",
    "is_valid_correlation_id",
]

CORRELATION_ID_HEADER: str = "X-Correlation-ID"

# UUID v4 pattern only
_UUID4_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


def generate_correlation_id() -> str:
    """Generate a new UUID v4 correlation ID."""
    return str(uuid.uuid4())


def is_valid_correlation_id(value: str | None) -> bool:
    """Return True when the value is a valid UUID v4 correlation ID."""
    if not value:
        return False
    return bool(_UUID4_RE.match(value))


def sanitize_correlation_id(value: str | None) -> str:
    """
    Accept the caller's correlation ID if it is a valid UUID v4.
    Generate a new one otherwise.
    Correlation IDs must not contain user text or secrets.
    """
    if value and is_valid_correlation_id(value):
        return value.lower()
    return generate_correlation_id()
