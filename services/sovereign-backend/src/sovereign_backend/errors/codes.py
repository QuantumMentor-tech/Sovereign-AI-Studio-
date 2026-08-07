"""
Stable public error codes for the Sovereign backend API — Step 24 (updated).
Cross-layer taxonomy aligned with observability/error_taxonomy.py.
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
    # Step 24 additions
    "ERR_DATABASE_NOT_CONFIGURED",
    "ERR_BACKEND_UNAVAILABLE",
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
ERR_DATABASE_NOT_CONFIGURED: Final[str] = "database_not_configured"
ERR_BACKEND_UNAVAILABLE: Final[str] = "backend_unavailable"
