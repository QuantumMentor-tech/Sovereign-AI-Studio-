"""
Cross-layer error taxonomy — Step 24.
Stable categories, retryability rules, safe presentation.
No exception types, no stack traces, no paths, no secrets.
"""
from __future__ import annotations
from typing import Final, Literal

__all__ = [
    "ErrorCategory",
    "CATEGORY_MAP",
    "RETRYABLE_CODES",
    "get_category",
    "is_retryable",
]

ErrorCategory = Literal[
    "authentication",
    "authorization",
    "validation",
    "not-found",
    "conflict",
    "capacity",
    "timeout",
    "cancellation",
    "unavailable",
    "dependency",
    "protocol",
    "integrity",
    "internal",
]

# Maps stable error codes to their category
CATEGORY_MAP: dict[str, ErrorCategory] = {
    # authentication
    "authentication_failed":           "authentication",
    # authorization
    "host_not_allowed":                "authorization",
    # validation
    "validation_failed":               "validation",
    "invalid_request":                 "validation",
    "request_too_large":               "validation",
    "task_parameters_invalid":         "validation",
    "task_version_not_supported":      "validation",
    # not-found
    "not_found":                       "not-found",
    "job_not_found":                   "not-found",
    "task_not_found":                  "not-found",
    # conflict
    "idempotency_conflict":            "conflict",
    "cancellation_invalid_state":      "conflict",
    "method_not_allowed":              "conflict",
    # capacity
    "job_queue_full":                  "capacity",
    "job_result_too_large":            "capacity",
    "job_parameters_too_large":        "capacity",
    # timeout
    "job_timed_out":                   "timeout",
    "backend_request_timeout":         "timeout",
    # cancellation
    "job_cancelled":                   "cancellation",
    # unavailable
    "service_not_ready":               "unavailable",
    "service_shutting_down":           "unavailable",
    "task_disabled":                   "unavailable",
    "backend_unavailable":             "unavailable",
    # dependency
    "database_not_configured":         "dependency",
    "event_stream_disconnected":       "dependency",
    # protocol
    "backend_service_mismatch":        "protocol",
    "backend_start_protocol_mismatch": "protocol",
    # integrity
    "job_result_invalid":              "integrity",
    "backend_metadata_invalid":        "integrity",
    # internal
    "internal_error":                  "internal",
    "internal_job_error":              "internal",
    "job_execution_failed":            "internal",
}

# Codes the caller may safely retry
RETRYABLE_CODES: frozenset[str] = frozenset({
    "job_queue_full",
    "backend_request_timeout",
    "backend_unavailable",
    "event_stream_disconnected",
    "service_not_ready",
})

# Non-retryable by category (defaults when code not in RETRYABLE_CODES)
_NON_RETRYABLE_CATEGORIES: frozenset[ErrorCategory] = frozenset({
    "authentication", "authorization", "validation",
    "not-found", "conflict", "cancellation",
    "integrity", "protocol", "internal",
})


def get_category(code: str) -> ErrorCategory:
    """Return the category for a given error code, defaulting to 'internal'."""
    return CATEGORY_MAP.get(code, "internal")


def is_retryable(code: str) -> bool:
    """Return True when the client may safely retry the operation."""
    if code in RETRYABLE_CODES:
        return True
    cat = get_category(code)
    return cat not in _NON_RETRYABLE_CATEGORIES
