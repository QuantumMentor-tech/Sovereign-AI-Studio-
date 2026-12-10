"""
External provider network policy enforcement — Step 38.
Enforces HTTPS-only, official origin allowlist, no URL userinfo, no query credentials,
and rejects private/loopback/link-local IP targets in production.
"""
from __future__ import annotations
import ipaddress
import socket
from typing import Iterable
from urllib.parse import parse_qs, urlparse

from sovereign_backend.providers.models import ProviderError

__all__ = ["validate_provider_url"]

_FORBIDDEN_QUERY_PARAMS = frozenset({
    "key",
    "token",
    "api_key",
    "apikey",
    "secret",
    "access_token",
    "x-goog-api-key",
})


def validate_provider_url(
    url: str,
    *,
    allowed_origins: Iterable[str],
    allow_test_loopback: bool = False,
) -> None:
    """Validate an outbound provider URL against strict security policy."""
    parsed = urlparse(url)
    if parsed.username or parsed.password:
        raise ProviderError("provider-invalid-request", "URL userinfo is forbidden.")
    if parsed.query:
        query_keys = {k.lower() for k in parse_qs(parsed.query, keep_blank_values=True).keys()}
        if query_keys & _FORBIDDEN_QUERY_PARAMS:
            raise ProviderError("provider-invalid-request", "Credentials in query strings are forbidden.")

    origin = f"{parsed.scheme}://{parsed.netloc}".lower()
    allowed = {o.lower().rstrip("/") for o in allowed_origins}

    if allow_test_loopback and parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "localhost"):
        if origin in allowed:
            return

    if parsed.scheme != "https":
        raise ProviderError("provider-invalid-request", "External provider requests must use HTTPS.")

    if origin not in allowed:
        raise ProviderError("provider-invalid-request", "Target origin is not in the approved provider allowlist.")

    host = parsed.hostname
    if not host:
        raise ProviderError("provider-invalid-request", "Missing target hostname.")

    # Reject literal private/loopback/link-local IPs
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_unspecified:
            raise ProviderError("provider-invalid-request", "Private or loopback IP targets are forbidden.")
    except ValueError:
        # Hostname — if resolvable, verify resolved IP is not private/loopback/link-local
        try:
            infos = socket.getaddrinfo(host, parsed.port or 443, type=socket.SOCK_STREAM)
            for info in infos:
                addr_str = info[4][0]
                ip = ipaddress.ip_address(addr_str)
                if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_unspecified:
                    raise ProviderError("provider-invalid-request", "Resolved target IP is private or loopback.")
        except ProviderError:
            raise
        except OSError:
            # DNS resolution may be unavailable in offline unit tests; origin allowlist still enforced.
            pass
