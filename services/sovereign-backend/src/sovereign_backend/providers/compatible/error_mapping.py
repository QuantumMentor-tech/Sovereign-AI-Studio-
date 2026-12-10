"""
Compatible provider error normalization — Step 42.
Rejects redirects with `provider-redirect-rejected` and HTML/invalid payloads.
"""
from __future__ import annotations
from typing import Optional

from sovereign_backend.providers.models import ProviderError

__all__ = ["normalize_compatible_http_error", "redirect_rejected_error"]


def redirect_rejected_error(req_id: Optional[str] = None) -> ProviderError:
    return ProviderError(
        "provider-protocol-error",
        "provider-redirect-rejected: HTTP redirects are disabled for compatible providers.",
        retryable=False,
        provider_request_id=req_id,
    )


def normalize_compatible_http_error(
    status: int,
    headers: dict[str, str],
) -> ProviderError:
    req_id = headers.get("x-request-id")
    retry_after: Optional[float] = None
    ra_raw = headers.get("retry-after")
    if ra_raw:
        try:
            retry_after = float(ra_raw)
        except ValueError:
            retry_after = None

    if 300 <= status < 400:
        return redirect_rejected_error(req_id)
    if status == 401:
        return ProviderError("provider-authentication-failed", "Compatible provider authentication failed.", retryable=False, provider_request_id=req_id)
    if status == 403:
        return ProviderError("provider-permission-denied", "Compatible provider permission denied.", retryable=False, provider_request_id=req_id)
    if status == 404:
        return ProviderError("provider-model-not-found", "Requested model not found on compatible provider.", retryable=False, provider_request_id=req_id)
    if status == 429:
        return ProviderError("provider-rate-limited", "Compatible provider rate limit reached.", retryable=True, retry_after_seconds=retry_after, provider_request_id=req_id)
    if status in (400, 422):
        return ProviderError("provider-invalid-request", "Compatible provider rejected the request.", retryable=False, provider_request_id=req_id)
    if status >= 500:
        return ProviderError("provider-unavailable", "Compatible provider is temporarily unavailable.", retryable=True, provider_request_id=req_id)
    return ProviderError("provider-protocol-error", f"Unexpected HTTP status {status} from compatible provider.", retryable=False, provider_request_id=req_id)
