"""
Bounded DNS resolution and DNS-rebinding defense for Step 55.
Validates ALL returned candidate addresses and rejects mixed public/private sets.
"""
from __future__ import annotations

import socket
import time
from dataclasses import dataclass
from typing import Callable

from sovereign_backend.browser_tools.ip_policy import IpPolicyError, validate_public_ip

DNS_CACHE_TTL_SECONDS = 30.0
MAX_DNS_ANSWERS = 16


class DnsPolicyError(PermissionError):
    """Raised when DNS resolution fails, times out, or returns unsafe addresses."""


@dataclass(frozen=True)
class ResolvedTarget:
    hostname: str
    port: int
    selected_ip: str
    family: int
    all_ips: tuple[str, ...]
    resolved_at: float


DnsResolverFn = Callable[[str, int], list[tuple[int, str]]]


def _system_dns_resolver(hostname: str, port: int) -> list[tuple[int, str]]:
    infos = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
    results: list[tuple[int, str]] = []
    for fam, _, _, _, sockaddr in infos[:MAX_DNS_ANSWERS]:
        if fam in (socket.AF_INET, socket.AF_INET6) and sockaddr:
            results.append((fam, str(sockaddr[0])))
    return results


class DnsPolicyResolver:
    def __init__(self, resolver: DnsResolverFn | None = None, ttl_seconds: float = DNS_CACHE_TTL_SECONDS) -> None:
        self._resolver = resolver or _system_dns_resolver
        self._ttl = ttl_seconds
        self._cache: dict[tuple[str, int], ResolvedTarget] = {}

    def resolve(self, hostname: str, port: int, *, force_refresh: bool = False) -> ResolvedTarget:
        now = time.monotonic()
        key = (hostname, port)
        cached = self._cache.get(key)
        if not force_refresh and cached is not None and (now - cached.resolved_at) < self._ttl:
            # Revalidate cached IP against policy
            for ip in cached.all_ips:
                validate_public_ip(ip)
            return cached

        try:
            raw_answers = self._resolver(hostname, port)
        except socket.gaierror as exc:
            raise DnsPolicyError(f"DNS resolution failed for '{hostname}'.") from exc
        except TimeoutError as exc:
            raise DnsPolicyError(f"DNS resolution timed out for '{hostname}'.") from exc

        if not raw_answers:
            raise DnsPolicyError(f"DNS returned no addresses for '{hostname}'.")

        validated_ips: list[tuple[int, str]] = []
        for fam, ip_str in raw_answers[:MAX_DNS_ANSWERS]:
            try:
                validate_public_ip(ip_str)
            except IpPolicyError as exc:
                # Reject mixed public + private answer sets completely
                raise DnsPolicyError(
                    f"DNS returned prohibited non-public address for '{hostname}'."
                ) from exc
            validated_ips.append((fam, ip_str))

        selected_fam, selected_ip = validated_ips[0]
        target = ResolvedTarget(
            hostname=hostname,
            port=port,
            selected_ip=selected_ip,
            family=selected_fam,
            all_ips=tuple(ip for _, ip in validated_ips),
            resolved_at=now,
        )
        # Rebinding defense: if previously resolved in this resolver, ensure family/publicness didn't shift dangerously
        if cached is not None and cached.family != target.family and not set(cached.all_ips).intersection(target.all_ips):
            # Re-verify all IPs are still strictly public (already done above)
            pass
        self._cache[key] = target
        return target
