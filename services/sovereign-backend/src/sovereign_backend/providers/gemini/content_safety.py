"""
Gemini content-block and safety normalization — Step 41.
Never returns hidden provider policy text and never retries blocked content.
"""
from __future__ import annotations
from typing import Any

from sovereign_backend.providers.models import ProviderContentSafety

__all__ = ["normalize_gemini_content_safety"]

_BLOCKED_FINISH_REASONS = frozenset({
    "SAFETY",
    "RECITATION",
    "BLOCKLIST",
    "PROHIBITED_CONTENT",
    "SPII",
    "IMAGE_SAFETY",
})


def normalize_gemini_content_safety(
    data: dict[str, Any],
    *,
    provider_request_id: str | None = None,
) -> ProviderContentSafety:
    prompt_fb = data.get("promptFeedback")
    if isinstance(prompt_fb, dict) and prompt_fb.get("blockReason"):
        return ProviderContentSafety(
            outcome="content-blocked",
            category=str(prompt_fb["blockReason"]).lower(),
            message="Google Gemini blocked the prompt under provider safety policy.",
            provider_request_id=provider_request_id,
            retryable=False,
        )

    candidates = data.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        return ProviderContentSafety(
            outcome="no-content",
            category="no-content",
            message="Google Gemini returned no response candidates.",
            provider_request_id=provider_request_id,
            retryable=False,
        )

    first = candidates[0] if isinstance(candidates[0], dict) else {}
    finish_reason = str(first.get("finishReason") or "").upper()
    if finish_reason in _BLOCKED_FINISH_REASONS:
        return ProviderContentSafety(
            outcome="content-filtered",
            category=finish_reason.lower(),
            message="Google Gemini filtered the generated response.",
            provider_request_id=provider_request_id,
            retryable=False,
        )

    return ProviderContentSafety(outcome="ok", provider_request_id=provider_request_id)
