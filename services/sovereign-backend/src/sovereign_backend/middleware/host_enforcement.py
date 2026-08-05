"""
Host header enforcement middleware.
Rejects requests with non-loopback Host headers.
Does not trust X-Forwarded-Host or proxy headers.
"""
from __future__ import annotations

import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from sovereign_backend.errors.codes import ERR_HOST_NOT_ALLOWED
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.security.network_policy import is_approved_host_header

__all__ = ["HostEnforcementMiddleware"]

logger = logging.getLogger(__name__)


class HostEnforcementMiddleware(BaseHTTPMiddleware):
    """
    Enforce that incoming requests carry an approved loopback Host header.
    Rejects forwarded-host and proxy headers.
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        host = request.headers.get("host")

        if not is_approved_host_header(host):
            req_id = getattr(getattr(request, "state", None), "request_id", None)
            env = make_error_envelope(
                code=ERR_HOST_NOT_ALLOWED,
                message="Host not permitted.",
                request_id=req_id,
            )
            return JSONResponse(status_code=400, content=env.model_dump())

        return await call_next(request)
