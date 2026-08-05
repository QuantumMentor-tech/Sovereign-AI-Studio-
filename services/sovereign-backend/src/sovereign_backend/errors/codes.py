"""
Stable public error codes for the Sovereign backend API.
Do not expose Python exception class names as public codes.
"""
from typing import Final

__all__ = [
    "ERR_AUTHENTICATION_FAILED",
    "ERR_INVALID_REQUEST",
    "ERR_REQUEST_TOO_LARGE",
    "ERR_HOST_NOT_ALLOWED",
    "ERR_NOT_FOUND",
    "ERR_METHOD_NOT_ALLOWED",
    "ERR_VALIDATION_FAILED",
    "ERR_SERVICE_NOT_READY",
    "ERR_INTERNAL_ERROR",
]

ERR_AUTHENTICATION_FAILED: Final[str] = "authentication_failed"
ERR_INVALID_REQUEST: Final[str] = "invalid_request"
ERR_REQUEST_TOO_LARGE: Final[str] = "request_too_large"
ERR_HOST_NOT_ALLOWED: Final[str] = "host_not_allowed"
ERR_NOT_FOUND: Final[str] = "not_found"
ERR_METHOD_NOT_ALLOWED: Final[str] = "method_not_allowed"
ERR_VALIDATION_FAILED: Final[str] = "validation_failed"
ERR_SERVICE_NOT_READY: Final[str] = "service_not_ready"
ERR_INTERNAL_ERROR: Final[str] = "internal_error"
