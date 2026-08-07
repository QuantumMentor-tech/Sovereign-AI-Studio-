"""
Request-context middleware — Step 24 (updated).
Attaches request ID and correlation ID to every request.
Correlation ID: X-Correlation-ID header (UUID v4 only).
Request ID: X-Request-ID header (existing behavior preserved).
"""
from __future__ import annotations
import re
import time
import uuid
import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from sovereign_backend.constants import REQUEST_ID_HEADER
from sovereign_backend.observability.correlation import (
    CORRELATION_ID_HEADER,
    sanitize_correlation_id,
)

__all__ = ["RequestContextMiddleware"]

logger = logging.getLogger(__name__)

_SAFE_REQUEST_ID_RE = re.compile(r"^[a-zA-Z0-9_\-]{1,64}$")


def _generate_request_id() -> str:
    return str(uuid.uuid4())


def _sanitize_request_id(value: str | None) -> str:
    if value and _SAFE_REQUEST_ID_RE.match(value):
        return value
    return _generate_request_id()


class RequestContextMiddleware(BaseHTTPMiddleware):
    """
    Attaches request ID and correlation ID to every request.
    Returns both in response headers.
    Logs safe request-completion events.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        caller_req_id = request.headers.get(REQUEST_ID_HEADER)
        request_id = _sanitize_request_id(caller_req_id)

        caller_corr_id = request.headers.get(CORRELATION_ID_HEADER)
        correlation_id = sanitize_correlation_id(caller_corr_id)

        request.state.request_id = request_id
        request.state.correlation_id = correlation_id

        start = time.monotonic()
        response: Response | None = None

        try:
            response = await call_next(request)
        finally:
            duration_ms = round((time.monotonic() - start) * 1000, 1)
            status = response.status_code if response is not None else 0
            logger.info(
                "",
                extra={
                    "request_id": request_id,
                    "correlation_id": correlation_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": status,
                    "duration_ms": duration_ms,
                },
            )

        response.headers[REQUEST_ID_HEADER] = request_id
        response.headers[CORRELATION_ID_HEADER] = correlation_id
        return response
