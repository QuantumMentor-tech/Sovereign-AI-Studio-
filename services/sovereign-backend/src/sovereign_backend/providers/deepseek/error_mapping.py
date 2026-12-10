"""
DeepSeek HTTP error normalization — Step 42.
Never returns raw provider response bodies or credentials.
"""
from __future__ import annotations
import json
from typing import Optional

from sovereign_backend.providers.models import ProviderError

__all__ = ["normalize_deepseek_http_error"]


def normalize_deepseek_http_error(
    status: int,
    headers: dict[str, str],
    body_bytes: bytes,
) -> ProviderError:
    req_id = headers.get("x-request-id") or headers.get("x-ds-request-id")
    retry_after: Optional[float] = None
    ra_raw = headers.get("retry-after")
    if ra_raw:
        try:
            retry_after = float(ra_raw)
        except ValueError:
            retry_after = None

    err_code = ""
    try:
        parsed = json.loads(body_bytes.decode("utf-8", errors="replace"))
        if isinstance(parsed, dict) and isinstance(parsed.get("error"), dict):
            err_code = str(parsed["error"].get("code") or "")
    except Exception:
        pass

    if status == 401:
        return ProviderError("provider-authentication-failed", "DeepSeek authentication failed.", retryable=False, provider_request_id=req_id)
    if status == 402:
        return ProviderError("provider-quota-exhausted", "DeepSeek account balance insufficient.", retryable=False, provider_request_id=req_id)
    if status == 403:
        return ProviderError("provider-permission-denied", "DeepSeek permission denied.", retryable=False, provider_request_id=req_id)
    if status == 404:
        return ProviderError("provider-model-not-found", "Requested DeepSeek model was not found.", retryable=False, provider_request_id=req_id)
    if status == 429:
        if "quota" in err_code.lower():
            return ProviderError("provider-quota-exhausted", "DeepSeek quota exhausted.", retryable=False, provider_request_id=req_id)
        return ProviderError("provider-rate-limited", "DeepSeek rate limit reached.", retryable=True, retry_after_seconds=retry_after, provider_request_id=req_id)
    if status in (400, 422):
        return ProviderError("provider-invalid-request", "DeepSeek rejected the request parameters.", retryable=False, provider_request_id=req_id)
    if status == 503:
        return ProviderError("provider-unavailable", "DeepSeek service is overloaded or unavailable.", retryable=True, retry_after_seconds=retry_after, provider_request_id=req_id)
    if status >= 500:
        return ProviderError("provider-internal-error", "DeepSeek encountered an internal server error.", retryable=True, provider_request_id=req_id)
    return ProviderError("provider-protocol-error", f"Unexpected DeepSeek HTTP status {status}.", retryable=False, provider_request_id=req_id)
