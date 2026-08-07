"""
Normalized API error envelope — Step 24 (updated).
Added: correlation_id, retryable, category.
No stack traces. No exception names. No private paths. No tokens.
"""
from __future__ import annotations
from typing import Any
from pydantic import BaseModel, Field

__all__ = ["ErrorDetail", "ErrorEnvelope", "make_error_envelope"]


class ErrorDetail(BaseModel):
    """Optional safe detail for an error."""
    model_config = {"frozen": True, "extra": "forbid"}
    field: str | None = Field(default=None, description="Field name for validation errors")
    reason: str | None = Field(default=None, description="Safe human-readable reason")


class ErrorBody(BaseModel):
    """The nested error object within the envelope."""
    model_config = {"frozen": True, "extra": "forbid"}
    code: str = Field(description="Stable public error code")
    category: str = Field(default="internal", description="Error category")
    message: str = Field(description="Safe client-facing message")
    retryable: bool = Field(default=False, description="Whether the client may retry")
    request_id: str | None = Field(default=None, description="Request ID")
    correlation_id: str | None = Field(default=None, description="Correlation ID")
    details: list[ErrorDetail] | None = Field(default=None)


class ErrorEnvelope(BaseModel):
    """Normalized error envelope for all error responses."""
    model_config = {"frozen": True, "extra": "forbid"}
    error: ErrorBody


def make_error_envelope(
    code: str,
    message: str,
    request_id: str | None = None,
    correlation_id: str | None = None,
    details: list[ErrorDetail] | None = None,
) -> ErrorEnvelope:
    """Create a normalized error envelope with taxonomy metadata."""
    from sovereign_backend.observability.error_taxonomy import get_category, is_retryable
    return ErrorEnvelope(
        error=ErrorBody(
            code=code,
            category=get_category(code),
            message=message,
            retryable=is_retryable(code),
            request_id=request_id,
            correlation_id=correlation_id,
            details=details,
        )
    )
