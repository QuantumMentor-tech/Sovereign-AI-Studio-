"""
Normalized API error envelope model.
No stack traces. No Python exception names. No private paths. No tokens.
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
    message: str = Field(description="Safe client-facing message")
    request_id: str | None = Field(default=None, description="Request ID for correlation")
    details: list[ErrorDetail] | None = Field(default=None, description="Optional safe detail list")


class ErrorEnvelope(BaseModel):
    """
    Normalized error envelope returned for all error responses.

    Shape: {"error": {"code": "...", "message": "...", "request_id": "...", "details": null}}
    """

    model_config = {"frozen": True, "extra": "forbid"}

    error: ErrorBody


def make_error_envelope(
    code: str,
    message: str,
    request_id: str | None = None,
    details: list[ErrorDetail] | None = None,
) -> ErrorEnvelope:
    """Create a normalized error envelope."""
    return ErrorEnvelope(
        error=ErrorBody(
            code=code,
            message=message,
            request_id=request_id,
            details=details,
        )
    )
