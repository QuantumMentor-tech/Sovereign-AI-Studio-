"""
Exception handlers for FastAPI.
Returns normalized error envelopes. No raw tracebacks. No secret logging.
"""
from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from sovereign_backend.errors.codes import (
    ERR_AUTHENTICATION_FAILED,
    ERR_INTERNAL_ERROR,
    ERR_INVALID_REQUEST,
    ERR_METHOD_NOT_ALLOWED,
    ERR_NOT_FOUND,
    ERR_REQUEST_TOO_LARGE,
    ERR_VALIDATION_FAILED,
)
from sovereign_backend.errors.models import make_error_envelope

logger = logging.getLogger(__name__)

__all__ = ["register_exception_handlers"]

_AUTH_STATUS_CODES = frozenset({401, 403})


def _get_request_id(request: Request) -> str | None:
    """Extract request ID from request state if available."""
    try:
        return getattr(request.state, "request_id", None)
    except Exception:
        return None


def _envelope_response(code: str, message: str, status_code: int, request_id: str | None) -> JSONResponse:
    env = make_error_envelope(code=code, message=message, request_id=request_id)
    headers = {}
    if status_code == 401:
        headers["WWW-Authenticate"] = "Bearer"
    return JSONResponse(
        status_code=status_code,
        content=env.model_dump(),
        headers=headers,
    )


async def _handle_starlette_http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    req_id = _get_request_id(request)
    status = exc.status_code

    # Pass through structured error envelopes from route handlers (job system etc.)
    if isinstance(exc.detail, dict) and "error" in exc.detail:
        headers = {}
        if status == 401:
            headers["WWW-Authenticate"] = "Bearer"
        return JSONResponse(status_code=status, content=exc.detail, headers=headers)

    if status == 404:
        return _envelope_response(ERR_NOT_FOUND, "The requested resource was not found.", status, req_id)
    if status == 405:
        return _envelope_response(ERR_METHOD_NOT_ALLOWED, "Method not allowed.", status, req_id)
    if status in _AUTH_STATUS_CODES:
        return _envelope_response(ERR_AUTHENTICATION_FAILED, "Authentication is required.", status, req_id)
    if status == 413:
        return _envelope_response(ERR_REQUEST_TOO_LARGE, "Request body exceeds the size limit.", status, req_id)

    # Generic HTTP error — use the status detail but no raw exception
    safe_message = "An error occurred processing the request."
    return _envelope_response(ERR_INVALID_REQUEST, safe_message, status, req_id)


async def _handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    req_id = _get_request_id(request)
    return _envelope_response(ERR_VALIDATION_FAILED, "Request validation failed.", 422, req_id)


async def _handle_unhandled(request: Request, exc: Exception) -> JSONResponse:
    req_id = _get_request_id(request)
    # Log safely — no request body, no secret, no environment dump
    logger.error(
        '{"event": "unhandled_exception", "error_type": "%s", "request_id": "%s"}',
        type(exc).__name__,
        req_id or "none",
    )
    return _envelope_response(ERR_INTERNAL_ERROR, "An internal service error occurred.", 500, req_id)


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the FastAPI application."""
    app.add_exception_handler(StarletteHTTPException, _handle_starlette_http)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, _handle_validation_error)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, _handle_unhandled)  # type: ignore[arg-type]
