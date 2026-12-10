"""
Bounded retry policy for external LLM providers — Step 38.
"""
from __future__ import annotations
from typing import Optional

from sovereign_backend.providers.models import ProviderError, RETRYABLE_ERROR_CATEGORIES

__all__ = [
    "MAX_PROVIDER_RETRIES",
    "RETRY_DELAYS_SECONDS",
    "MAX_RETRY_AFTER_SECONDS",
    "compute_retry_delay",
]

MAX_PROVIDER_RETRIES = 2
RETRY_DELAYS_SECONDS: tuple[float, ...] = (0.25, 0.75)
MAX_RETRY_AFTER_SECONDS = 30.0


def compute_retry_delay(
    error: ProviderError,
    attempt_index: int,
    *,
    stream_delta_emitted: bool = False,
) -> Optional[float]:
    """
    Return bounded retry delay in seconds, or None if the error must not be retried.
    Never retries after a visible stream delta has been emitted.
    """
    if stream_delta_emitted:
        return None
    if attempt_index >= MAX_PROVIDER_RETRIES:
        return None
    if not error.retryable or error.category not in RETRYABLE_ERROR_CATEGORIES:
        return None
    if error.retry_after_seconds is not None and error.retry_after_seconds > 0:
        return min(float(error.retry_after_seconds), MAX_RETRY_AFTER_SECONDS)
    return RETRY_DELAYS_SECONDS[attempt_index]
