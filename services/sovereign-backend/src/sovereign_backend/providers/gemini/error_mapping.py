"""
Gemini HTTP and API error normalization — Step 41.
Never returns raw provider response bodies or credentials.
"""
from __future__ import annotations
import json
from typing import Optional

from sovereign_backend.providers.models import ProviderError

__all__ = ["normalize_gemini_http_error"]


def normalize_gemini_http_error(
    status: int,
    headers: dict[str, str],
    body_bytes: bytes,
) -> ProviderError:
    req_id = headers.get("x-request-id") or headers.get("x-goog-request-id")
    retry_after: Optional[float] = None
    ra_raw = headers.get("retry-after")
    if ra_raw:
        try:
            retry_after = float(ra_raw)
        except ValueError:
            retry_after = None

    err_status = ""
    err_reason = ""
    try:
        parsed = json.loads(body_bytes.decode("utf-8", errors="replace"))
        if isinstance(parsed, dict) and isinstance(parsed.get("error"), dict):
            err_obj = parsed["error"]
            err_status = str(err_obj.get("status") or "").upper()
            details = err_obj.get("details")
            if isinstance(details, list):
                for d in details:
                    if isinstance(d, dict) and d.get("reason"):
                        err_reason = str(d["reason"]).upper()
                        break
    except Exception:
        pass

    if status == 401 or err_status == "UNAUTHENTICATED" or "API_KEY_INVALID" in err_reason:
        return ProviderError(
            "provider-authentication-failed",
            "Google Gemini authentication failed.",
            retryable=False,
            provider_request_id=req_id,
        )
    if status == 403 or err_status == "PERMISSION_DENIED":
        if "API_KEY_INVALID" in err_reason:
            return ProviderError(
                "provider-authentication-failed",
                "Google Gemini API key is invalid.",
                retryable=False,
                provider_request_id=req_id,
            )
        return ProviderError(
            "provider-permission-denied",
            "Google Gemini permission denied.",
            retryable=False,
            provider_request_id=req_id,
        )
    if status == 404 or err_status == "NOT_FOUND":
        return ProviderError(
            "provider-model-not-found",
            "Requested Google Gemini model was not found.",
            retryable=False,
            provider_request_id=req_id,
        )
    if status == 429 or err_status == "RESOURCE_EXHAUSTED":
        if "QUOTA" in err_reason and retry_after is None:
            return ProviderError(
                "provider-quota-exhausted",
                "Google Gemini quota exhausted.",
                retryable=False,
                provider_request_id=req_id,
            )
        return ProviderError(
            "provider-rate-limited",
            "Google Gemini rate limit reached.",
            retryable=True,
            retry_after_seconds=retry_after,
            provider_request_id=req_id,
        )
    if status in (400, 422) or err_status == "INVALID_ARGUMENT":
        return ProviderError(
            "provider-invalid-request",
            "Google Gemini rejected the request parameters.",
            retryable=False,
            provider_request_id=req_id,
        )
    if status == 503 or err_status == "UNAVAILABLE":
        return ProviderError(
            "provider-unavailable",
            "Google Gemini service is temporarily unavailable.",
            retryable=True,
            retry_after_seconds=retry_after,
            provider_request_id=req_id,
        )
    if status == 504 or err_status == "DEADLINE_EXCEEDED":
        return ProviderError(
            "provider-timeout",
            "Google Gemini request timed out.",
            retryable=True,
            provider_request_id=req_id,
        )
    if status >= 500:
        return ProviderError(
            "provider-internal-error",
            "Google Gemini encountered an internal server error.",
            retryable=True,
            provider_request_id=req_id,
        )
    return ProviderError(
        "provider-protocol-error",
        f"Unexpected Google Gemini HTTP status {status}.",
        retryable=False,
        provider_request_id=req_id,
    )
