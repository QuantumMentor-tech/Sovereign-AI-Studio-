"""
Network policy enforcement.
Validates that the bind host is exactly 127.0.0.1.
Validates incoming Host headers.
Does not trust forwarded-host or proxy headers.
"""
from __future__ import annotations

import re
from typing import Literal

__all__ = ["validate_bind_host", "is_approved_host_header", "validate_host_header"]

# Approved bind host — only loopback
APPROVED_BIND_HOST: Literal["127.0.0.1"] = "127.0.0.1"

# Host header pattern: 127.0.0.1 or 127.0.0.1:<port>
_APPROVED_HOST_RE = re.compile(r"^127\.0\.0\.1(?::\d{1,5})?$")


def validate_bind_host(host: str) -> None:
    """Raise ValueError if the bind host is not exactly 127.0.0.1."""
    if host != APPROVED_BIND_HOST:
        raise ValueError(
            f"Bind host must be exactly '127.0.0.1'. Got: {host!r}. "
            "Public interfaces, localhost, and IPv6 loopback are not permitted."
        )


def is_approved_host_header(host: str | None) -> bool:
    """
    Return True when the Host header is an approved loopback form.
    Approved: '127.0.0.1' or '127.0.0.1:<port>'.
    """
    if host is None:
        return False
    return bool(_APPROVED_HOST_RE.match(host.strip()))


def validate_host_header(host: str | None) -> None:
    """
    Raise ValueError when the Host header is not approved.
    Does not trust X-Forwarded-Host or similar proxy headers.
    """
    if not is_approved_host_header(host):
        raise ValueError(
            f"Host header not allowed: {host!r}. "
            "Only '127.0.0.1' or '127.0.0.1:<port>' are permitted."
        )
