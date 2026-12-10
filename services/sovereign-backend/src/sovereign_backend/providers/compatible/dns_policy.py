"""
DNS resolution and SSRF IP-blocklist defense for compatible providers — Step 42.
Validates every resolved IP address before every connection and rejects private,
loopback, link-local, metadata, benchmark, documentation, and reserved ranges.
"""
from __future__ import annotations
import ipaddress
import socket
from typing import Callable

from sovereign_backend.providers.models import ProviderError

__all__ = ["validate_resolved_ip", "resolve_and_validate_host"]

_BLOCKED_NETWORKS = (
    ipaddress.ip_network((0, 8)),              # This host on this network (0/8)
    ipaddress.ip_network((0x0A000000, 8)),      # RFC 1918 10/8 Private
    ipaddress.ip_network("100.64.0.0/10"),      # CGNAT
    ipaddress.ip_network("127.0.0.0/8"),       # Loopback
    ipaddress.ip_network("169.254.0.0/16"),    # Link-local & AWS/GCP/Azure metadata
    ipaddress.ip_network("172.16.0.0/12"),     # Private
    ipaddress.ip_network((0xC0000000, 24)),     # IETF protocol assignments
    ipaddress.ip_network("192.0.2.0/24"),      # TEST-NET-1
    ipaddress.ip_network("192.168.0.0/16"),    # Private
    ipaddress.ip_network("198.18.0.0/15"),     # Benchmark
    ipaddress.ip_network("198.51.100.0/24"),   # TEST-NET-2
    ipaddress.ip_network("203.0.113.0/24"),    # TEST-NET-3
    ipaddress.ip_network((0xE0000000, 4)),      # Multicast
    ipaddress.ip_network((0xF0000000, 4)),      # Reserved & broadcast
    ipaddress.ip_network("::1/128"),           # IPv6 loopback
    ipaddress.ip_network("::/128"),            # Unspecified
    ipaddress.ip_network("fc00::/7"),          # IPv6 ULA
    ipaddress.ip_network("fe80::/10"),         # IPv6 link-local
    ipaddress.ip_network("ff00::/8"),          # IPv6 multicast
    ipaddress.ip_network("2001:db8::/32"),     # Documentation
    ipaddress.ip_network("fd00:ec2::254/128"), # AWS IPv6 metadata
)


def validate_resolved_ip(ip_str: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError as exc:
        raise ProviderError("provider-invalid-request", "Invalid resolved IP address.", retryable=False) from exc

    # Unmap IPv4-mapped IPv6 addresses
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped

    if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_unspecified or ip.is_reserved:
        raise ProviderError("provider-permission-denied", "Resolved network target is blocked by SSRF policy.", retryable=False)

    for net in _BLOCKED_NETWORKS:
        if ip in net:
            raise ProviderError("provider-permission-denied", "Resolved network target is blocked by SSRF policy.", retryable=False)
    return ip


def resolve_and_validate_host(
    hostname: str,
    port: int,
    *,
    resolver: Callable[..., list] = socket.getaddrinfo,
    allow_test_loopback: bool = False,
) -> list[str]:
    if allow_test_loopback and hostname in ("127.0.0.1", "localhost"):
        return ["127.0.0.1"]

    try:
        infos = resolver(hostname, port, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise ProviderError("provider-unavailable", "DNS resolution failed for compatible provider.", retryable=True) from exc

    if not infos:
        raise ProviderError("provider-unavailable", "No DNS addresses resolved for compatible provider.", retryable=False)

    validated: list[str] = []
    for info in infos:
        addr = info[4][0]
        validate_resolved_ip(addr)
        if addr not in validated:
            validated.append(addr)
    return validated
