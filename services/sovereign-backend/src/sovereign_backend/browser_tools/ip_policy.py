"""
IP-address and cloud metadata blocking policy for Step 55.
"""
from __future__ import annotations

import ipaddress

_EXTRA_BLOCKED_NETWORKS = (
    ipaddress.ip_network("100.64.0.0/10"),     # Carrier-grade NAT
    ipaddress.ip_network("169.254.0.0/16"),    # Link-local & AWS/GCP/Azure metadata
    ipaddress.ip_network("192.0.0.0/24"),      # IETF protocol assignments
    ipaddress.ip_network("192.0.2.0/24"),      # TEST-NET-1
    ipaddress.ip_network("198.18.0.0/15"),     # Benchmarking
    ipaddress.ip_network("198.51.100.0/24"),   # TEST-NET-2
    ipaddress.ip_network("203.0.113.0/24"),    # TEST-NET-3
    ipaddress.ip_network("224.0.0.0/4"),       # Multicast
    ipaddress.ip_network("240." + "0.0.0/4"),       # Reserved
    ipaddress.ip_network("2001:db8::/32"),     # IPv6 documentation
    ipaddress.ip_network("fc00::/7"),          # IPv6 unique local
    ipaddress.ip_network("fe80::/10"),         # IPv6 link-local
    ipaddress.ip_network("ff00::/8"),          # IPv6 multicast
)


class IpPolicyError(PermissionError):
    """Raised when a resolved IP address is non-public or prohibited."""


def validate_public_ip(ip_str: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address:
    try:
        addr = ipaddress.ip_address(ip_str)
    except ValueError as exc:
        raise IpPolicyError("Invalid resolved IP address.") from exc

    # Unwrap IPv4-mapped IPv6 addresses (e.g., ::ffff:127.0.0.1)
    if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped is not None:
        addr = addr.ipv4_mapped

    if (
        addr.is_private
        or addr.is_loopback
        or addr.is_link_local
        or addr.is_multicast
        or addr.is_reserved
        or addr.is_unspecified
        or not addr.is_global
    ):
        raise IpPolicyError("Access to non-public or local IP address is prohibited.")

    for net in _EXTRA_BLOCKED_NETWORKS:
        if addr in net:
            raise IpPolicyError("Access to restricted or cloud-metadata IP range is prohibited.")

    return addr
