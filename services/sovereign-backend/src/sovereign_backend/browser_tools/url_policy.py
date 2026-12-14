"""
URL scheme, normalization, credential rejection, and port policy for Step 55.
"""
from __future__ import annotations

import posixpath
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from sovereign_backend.browser_tools.idna_policy import normalize_hostname
from sovereign_backend.browser_tools.models import MAX_URL_LENGTH

BLOCKED_SCHEMES: frozenset[str] = frozenset({
    "file",
    "data",
    "javascript",
    "ftp",
    "ws",
    "wss",
    "chrome",
    "about",
    "blob",
    "mailto",
    "tel",
    "ssh",
    "smb",
    "nfs",
    "gopher",
})


class UrlPolicyError(ValueError):
    """Raised when a URL violates Step 55 scheme, length, credential, or port policy."""


def _normalize_path(raw_path: str) -> str:
    if not raw_path:
        return "/"
    decoded = unquote(raw_path)
    if "\x00" in decoded:
        raise UrlPolicyError("URL path contains NUL byte.")
    norm = posixpath.normpath(raw_path)
    if not norm.startswith("/"):
        norm = "/" + norm
    if raw_path.endswith("/") and not norm.endswith("/"):
        norm += "/"
    return norm


def validate_and_normalize_url(
    raw_url: str,
    *,
    allow_http: bool = False,
    preserve_query: bool = True,
) -> tuple[str, str, str, int, bool]:
    """
    Returns (normalized_url, display_url, hostname, port, http_warning).
    """
    if not isinstance(raw_url, str) or not raw_url.strip():
        raise UrlPolicyError("URL must be a non-empty string.")
    candidate = raw_url.strip()
    if len(candidate) > MAX_URL_LENGTH:
        raise UrlPolicyError(f"URL exceeds maximum length of {MAX_URL_LENGTH} characters.")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in candidate):
        raise UrlPolicyError("URL contains control characters.")

    parsed = urlsplit(candidate)
    scheme = (parsed.scheme or "").lower()
    if not scheme:
        raise UrlPolicyError("URL scheme is required.")
    if scheme in BLOCKED_SCHEMES or scheme not in {"https", "http"}:
        raise UrlPolicyError(f"URL scheme '{scheme}' is prohibited.")

    http_warning = False
    if scheme == "http":
        if not allow_http:
            raise UrlPolicyError("Plaintext HTTP is disabled by default; HTTPS is required.")
        http_warning = True

    if parsed.username is not None or parsed.password is not None or "@" in parsed.netloc:
        raise UrlPolicyError("Credentialed URLs (username/password) are prohibited.")

    if not parsed.hostname:
        raise UrlPolicyError("URL hostname is missing.")

    hostname = normalize_hostname(parsed.hostname)

    try:
        port = parsed.port
    except ValueError as exc:
        raise UrlPolicyError("Invalid URL port.") from exc

    default_port = 443 if scheme == "https" else 80
    if port is None:
        port = default_port
    elif port != default_port:
        raise UrlPolicyError(f"Non-default port {port} is prohibited in Step 55.")

    path = _normalize_path(parsed.path)
    query = parsed.query if preserve_query else ""

    netloc = hostname
    normalized_url = urlunsplit((scheme, netloc, path, query, ""))
    display_url = urlunsplit((scheme, netloc, path, query, ""))
    return normalized_url, display_url, hostname, port, http_warning
