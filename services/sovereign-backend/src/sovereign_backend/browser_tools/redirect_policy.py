"""
Redirect validation and hop-limit policy for Step 55.
"""
from __future__ import annotations

from urllib.parse import urljoin

from sovereign_backend.browser_tools.models import MAX_REDIRECTS
from sovereign_backend.browser_tools.network_guard import ApprovedConnectionTarget, NetworkGuard


class RedirectPolicyError(PermissionError):
    """Raised when redirects exceed the limit or target an unsafe destination."""


def validate_redirect_target(
    *,
    guard: NetworkGuard,
    current_url: str,
    location_header: str,
    hop_index: int,
    allow_http: bool = False,
) -> ApprovedConnectionTarget:
    if hop_index > MAX_REDIRECTS:
        raise RedirectPolicyError(f"Exceeded maximum redirect limit of {MAX_REDIRECTS}.")
    if not location_header or not location_header.strip():
        raise RedirectPolicyError("Redirect Location header is empty.")

    resolved_url = urljoin(current_url, location_header.strip())
    return guard.authorize_connection(
        resolved_url,
        allow_http=allow_http,
        force_dns_refresh=True,
    )
