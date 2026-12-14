"""
Hostname and IDNA normalization policy for Step 55.
Rejects localhost, .local, single-label hostnames, wildcards, and numeric-IP disguises.
"""
from __future__ import annotations

import ipaddress
import re

BLOCKED_HOSTNAMES: frozenset[str] = frozenset({
    "localhost",
    "localhost.localdomain",
    "ip6-localhost",
    "ip6-loopback",
    "metadata",
    "metadata.google.internal",
    "instance-data",
})

_NUMERIC_IPV4_RE = re.compile(r"^(?:0x[0-9a-f]+|0[0-7]+|[0-9]+)(?:\.(?:0x[0-9a-f]+|0[0-7]+|[0-9]+)){0,3}$", re.IGNORECASE)


class HostnamePolicyError(ValueError):
    """Raised when a hostname violates Step 55 public-network policy."""


def normalize_hostname(raw_host: str) -> str:
    if not raw_host or not isinstance(raw_host, str):
        raise HostnamePolicyError("Hostname is empty.")
    host = raw_host.strip().rstrip(".").lower()
    if not host:
        raise HostnamePolicyError("Hostname is empty.")
    if "*" in host or "?" in host:
        raise HostnamePolicyError("Wildcard hostnames are prohibited.")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in host):
        raise HostnamePolicyError("Hostname contains control characters.")

    # Reject direct IPv4/IPv6 literals (including bracketed IPv6)
    bare = host[1:-1] if host.startswith("[") and host.endswith("]") else host
    try:
        ipaddress.ip_address(bare)
        raise HostnamePolicyError("Direct numeric IP URLs are prohibited.")
    except ValueError:
        pass

    if _NUMERIC_IPV4_RE.match(bare):
        raise HostnamePolicyError("Numeric-only or obfuscated IP hostnames are prohibited.")

    # IDNA normalization
    try:
        ascii_host = bare.encode("idna").decode("ascii").lower()
    except UnicodeError as exc:
        raise HostnamePolicyError("Invalid internationalized domain name.") from exc

    if not ascii_host or len(ascii_host) > 253:
        raise HostnamePolicyError("Hostname length is invalid.")

    if ascii_host in BLOCKED_HOSTNAMES or ascii_host.endswith(".localhost") or ascii_host.endswith(".local") or ascii_host.endswith(".internal"):
        raise HostnamePolicyError("Local or internal hostnames are prohibited.")

    labels = ascii_host.split(".")
    if len(labels) < 2:
        raise HostnamePolicyError("Single-label hostnames are prohibited.")
    for label in labels:
        if not label or len(label) > 63 or label.startswith("-") or label.endswith("-"):
            raise HostnamePolicyError("Invalid DNS hostname label.")

    return ascii_host
