"""
Strict HTTPS base-URL validation for OpenAI-compatible providers — Step 42.
"""
from __future__ import annotations
import ipaddress
from urllib.parse import urlparse, urlunparse

from sovereign_backend.providers.models import ProviderError

__all__ = ["validate_compatible_base_url"]

_MAX_URL_LENGTH = 255
_FORBIDDEN_HOSTNAMES = frozenset({
    "localhost",
    "localhost.localdomain",
    "metadata.google.internal",
})


def validate_compatible_base_url(
    raw_url: str,
    *,
    allow_test_loopback: bool = False,
) -> tuple[str, str]:
    """
    Validate and normalize a compatible provider base URL to an HTTPS origin.
    Returns (normalized_base_url, normalized_hostname).
    """
    if not isinstance(raw_url, str):
        raise ProviderError("provider-invalid-request", "Base URL must be a string.", retryable=False)

    cleaned = raw_url.strip()
    if not cleaned or len(cleaned) > _MAX_URL_LENGTH:
        raise ProviderError("provider-invalid-request", "Base URL is empty or exceeds 255 characters.", retryable=False)

    if any(ord(c) < 32 or ord(c) == 127 for c in cleaned):
        raise ProviderError("provider-invalid-request", "Base URL contains control characters.", retryable=False)

    lower = cleaned.lower()
    if "%" in lower and any(enc in lower for enc in ("%2e", "%2f", "%5c", "%00")):
        raise ProviderError("provider-invalid-request", "Base URL contains forbidden encoded characters.", retryable=False)

    parsed = urlparse(cleaned)
    if parsed.username or parsed.password:
        raise ProviderError("provider-invalid-request", "URL userinfo is forbidden.", retryable=False)
    if parsed.query:
        raise ProviderError("provider-invalid-request", "Query strings are forbidden in base URL.", retryable=False)
    if parsed.fragment:
        raise ProviderError("provider-invalid-request", "URL fragments are forbidden in base URL.", retryable=False)
    if parsed.path not in ("", "/"):
        raise ProviderError("provider-invalid-request", "Base URL must be an origin without a path.", retryable=False)

    if allow_test_loopback and parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "localhost"):
        port_part = f":{parsed.port}" if parsed.port else ""
        return urlunparse(("http", f"{parsed.hostname}{port_part}", "", "", "", "")), parsed.hostname

    if parsed.scheme != "https":
        raise ProviderError("provider-invalid-request", "Compatible providers must use HTTPS.", retryable=False)

    raw_host = parsed.hostname
    if not raw_host:
        raise ProviderError("provider-invalid-request", "Missing hostname in base URL.", retryable=False)
    if "*" in raw_host:
        raise ProviderError("provider-invalid-request", "Wildcard hostnames are forbidden.", retryable=False)

    try:
        ascii_host = raw_host.encode("idna").decode("ascii").lower().rstrip(".")
    except UnicodeError as exc:
        raise ProviderError("provider-invalid-request", "Invalid IDNA hostname.", retryable=False) from exc

    if not ascii_host or ascii_host in _FORBIDDEN_HOSTNAMES or ascii_host.endswith(".local"):
        raise ProviderError("provider-invalid-request", "Local or reserved hostnames are forbidden.", retryable=False)

    # Reject numeric IP hosts
    try:
        ipaddress.ip_address(ascii_host)
        raise ProviderError("provider-invalid-request", "Numeric IP hosts are forbidden for compatible providers.", retryable=False)
    except ValueError:
        pass

    port = parsed.port
    port_suffix = f":{port}" if port and port != 443 else ""
    return urlunparse(("https", f"{ascii_host}{port_suffix}", "", "", "", "")), ascii_host
