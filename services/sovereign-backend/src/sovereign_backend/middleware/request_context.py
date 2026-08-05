"""
Request-ID middleware.
Accepts a caller-provided request ID only when it matches a safe format.
Otherwise generates a UUID4. Attaches to request state and response header.
"""
from __future__ import annotations

import re
import uuid
import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from sovereign_backend.constants import REQUEST_ID_HEADER

__all__ = ["RequestContextMiddleware"]

logger = logging.getLogger(__name__)

# Allowed pattern: letters, numbers, hyphen, underscore — max 64 characters
_SAFE_REQUEST_ID_RE = re.compile(r"^[a-zA-Z0-9_\-]{1,64}$")


def _generate_request_id() -> str:
    return str(uuid.uuid4())


def _sanitize_request_id(value: str | None) -> str:
    """
    Accept the caller's request ID if it matches the safe pattern.
    Generate a new UUID4 otherwise.
    """
    if value and _SAFE_REQUEST_ID_RE.match(value):
        return value
    return _generate_request_id()


class RequestContextMiddleware(BaseHTTPMiddleware):
    """
    Attaches a request ID to every request.
    Returns the request ID in the X-Request-ID response header.
    Includes the request ID in structured request-completion log events.
    Does not log query strings, request bodies, or authorization headers.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        import time

        caller_id = request.headers.get(REQUEST_ID_HEADER)
        request_id = _sanitize_request_id(caller_id)

        # Attach to request state for downstream use
        request.state.request_id = request_id

        start = time.monotonic()

        try:
            response = await call_next(request)
        except Exception:
            raise
        finally:
            duration_ms = round((time.monotonic() - start) * 1000, 1)
            # Log safe fields — no body, no query, no auth header
            logger.info(
                "",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,  # path only, not full URL with query
                    "status_code": getattr(response, "status_code", 0) if "response" in dir() else 0,
                    "duration_ms": duration_ms,
                },
            )

        # Attach request ID to response
        response.headers[REQUEST_ID_HEADER] = request_id
        return response
