"""
Network guard combining URL policy, bounded DNS cache, and DNS-rebinding defense — Step 42.
Logs only hostname and policy result, never credentials, resolved IPs, or prompt content.
"""
from __future__ import annotations
import logging
import socket
import time
from typing import Callable
from urllib.parse import urlparse

from sovereign_backend.providers.compatible.dns_policy import resolve_and_validate_host
from sovereign_backend.providers.compatible.url_policy import validate_compatible_base_url

__all__ = ["CompatibleNetworkGuard"]

logger = logging.getLogger(__name__)
_DNS_CACHE_TTL_SECONDS = 30.0


class CompatibleNetworkGuard:
    def __init__(
        self,
        *,
        resolver: Callable[..., list] = socket.getaddrinfo,
        allow_test_loopback: bool = False,
    ) -> None:
        self._resolver = resolver
        self._allow_test_loopback = allow_test_loopback
        self._cache: dict[tuple[str, int], tuple[float, list[str]]] = {}

    def validate_before_connect(self, base_url: str) -> tuple[str, str, int]:
        norm_url, host = validate_compatible_base_url(
            base_url,
            allow_test_loopback=self._allow_test_loopback,
        )
        parsed = urlparse(norm_url)
        port = parsed.port or (80 if parsed.scheme == "http" else 443)

        now = time.monotonic()
        cached = self._cache.get((host, port))
        if cached and now < cached[0]:
            return norm_url, host, port

        try:
            addrs = resolve_and_validate_host(
                host,
                port,
                resolver=self._resolver,
                allow_test_loopback=self._allow_test_loopback,
            )
            self._cache[(host, port)] = (now + _DNS_CACHE_TTL_SECONDS, addrs)
            logger.info('{"event": "compatible_network_policy", "host": "%s", "result": "allowed"}', host)
            return norm_url, host, port
        except Exception:
            self._cache.pop((host, port), None)
            logger.warning('{"event": "compatible_network_policy", "host": "%s", "result": "blocked"}', host)
            raise

    def invalidate_cache(self) -> None:
        self._cache.clear()
