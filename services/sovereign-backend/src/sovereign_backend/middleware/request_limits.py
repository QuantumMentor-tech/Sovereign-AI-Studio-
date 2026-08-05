"""
Request-size protection middleware.
Rejects requests whose declared Content-Length exceeds the limit.
Returns a normalized 413 error envelope.
"""
from __future__ import annotations

import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from sovereign_backend.constants import MAX_REQUEST_BYTES_DEFAULT
from sovereign_backend.errors.codes import ERR_REQUEST_TOO_LARGE
from sovereign_backend.errors.models import make_error_envelope

__all__ = ["RequestSizeLimitMiddleware"]

logger = logging.getLogger(__name__)


class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    """
    Enforce a maximum request body size based on Content-Length.
    Does not read oversized bodies into memory.
    Rejects malformed or negative Content-Length values.
    """

    def __init__(self, app, max_bytes: int = MAX_REQUEST_BYTES_DEFAULT) -> None:
        super().__init__(app)
        self._max_bytes = max_bytes

    async def dispatch(self, request: Request, call_next) -> Response:
        content_length_header = request.headers.get("content-length")

        if content_length_header is not None:
            try:
                declared_length = int(content_length_header)
            except ValueError:
                req_id = getattr(getattr(request, "state", None), "request_id", None)
                env = make_error_envelope(
                    code=ERR_REQUEST_TOO_LARGE,
                    message="Invalid Content-Length header.",
                    request_id=req_id,
                )
                return JSONResponse(status_code=413, content=env.model_dump())

            if declared_length < 0:
                req_id = getattr(getattr(request, "state", None), "request_id", None)
                env = make_error_envelope(
                    code=ERR_REQUEST_TOO_LARGE,
                    message="Invalid Content-Length header.",
                    request_id=req_id,
                )
                return JSONResponse(status_code=413, content=env.model_dump())

            if declared_length > self._max_bytes:
                req_id = getattr(getattr(request, "state", None), "request_id", None)
                env = make_error_envelope(
                    code=ERR_REQUEST_TOO_LARGE,
                    message="Request body exceeds the size limit.",
                    request_id=req_id,
                )
                return JSONResponse(status_code=413, content=env.model_dump())

        return await call_next(request)
