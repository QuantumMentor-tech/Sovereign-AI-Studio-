"""
Bounded retry policy for Step 49.
"""
from __future__ import annotations

from dataclasses import dataclass

from sovereign_backend.execution.models import (
    MAX_ATTEMPTS_PER_TARGET,
    MAX_RETRIES_PER_RUN,
    MAX_RETRIES_PER_STEP,
    RETRY_BACKOFF_MS,
)

RETRYABLE_CATEGORIES: frozenset[str] = frozenset({
    "transient-runtime",
    "transient-provider",
    "timeout",
    "rate-limited",
})

NON_RETRYABLE_CATEGORIES: frozenset[str] = frozenset({
    "validation-error",
    "policy-denied",
    "authorization-invalid",
    "unsupported-kind",
    "cancelled",
    "internal-error",
})


@dataclass(frozen=True)
class RetryDecision:
    should_retry: bool
    backoff_ms: int
    reason: str


def evaluate_retry(
    *,
    failure_category: str,
    target_attempt_count: int,
    step_retry_count: int,
    run_total_retries: int,
    max_retries_per_run: int = MAX_RETRIES_PER_RUN,
) -> RetryDecision:
    if failure_category not in RETRYABLE_CATEGORIES:
        return RetryDecision(
            should_retry=False,
            backoff_ms=0,
            reason=f"Failure category '{failure_category}' is non-retryable.",
        )
    if target_attempt_count >= MAX_ATTEMPTS_PER_TARGET:
        return RetryDecision(
            should_retry=False,
            backoff_ms=0,
            reason=f"Target attempt limit ({MAX_ATTEMPTS_PER_TARGET}) reached.",
        )
    if step_retry_count >= MAX_RETRIES_PER_STEP:
        return RetryDecision(
            should_retry=False,
            backoff_ms=0,
            reason=f"Step retry limit ({MAX_RETRIES_PER_STEP}) reached.",
        )
    if run_total_retries >= max_retries_per_run:
        return RetryDecision(
            should_retry=False,
            backoff_ms=0,
            reason=f"Run retry limit ({max_retries_per_run}) reached.",
        )
    idx = min(step_retry_count, len(RETRY_BACKOFF_MS) - 1)
    backoff_ms = RETRY_BACKOFF_MS[idx]
    return RetryDecision(
        should_retry=True,
        backoff_ms=backoff_ms,
        reason=f"Retryable failure '{failure_category}'; scheduling retry with {backoff_ms}ms backoff.",
    )
