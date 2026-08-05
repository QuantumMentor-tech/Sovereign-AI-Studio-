"""
Bearer token authentication.
Uses secrets.compare_digest for constant-time comparison.
Never logs, prints, or returns tokens.
"""
from __future__ import annotations

import secrets
from dataclasses import dataclass

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from sovereign_backend.errors.codes import ERR_AUTHENTICATION_FAILED
from sovereign_backend.errors.models import make_error_envelope

__all__ = ["AuthenticatedClient", "require_auth"]


# Consistent non-enumerating message — same for missing, wrong, and malformed token
_AUTH_FAILED_MESSAGE = "Authentication is required."

_bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AuthenticatedClient:
    """Marker returned when a request is successfully authenticated."""

    # No user ID, no role, no session — loopback bearer only


def require_auth(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
) -> AuthenticatedClient:
    """
    FastAPI dependency that enforces bearer authentication.
    Returns AuthenticatedClient on success.
    Raises HTTP 401 with a consistent non-enumerating message on failure.
    """
    from fastapi import HTTPException

    def _fail() -> None:
        env = make_error_envelope(
            code=ERR_AUTHENTICATION_FAILED,
            message=_AUTH_FAILED_MESSAGE,
            request_id=getattr(getattr(request, "state", None), "request_id", None),
        )
        raise HTTPException(
            status_code=401,
            detail=env.model_dump(),
            headers={"WWW-Authenticate": "Bearer"},
        )

    if credentials is None:
        _fail()

    # Retrieve the expected token from application settings via app state
    try:
        settings = request.app.state.settings
        expected = settings.auth_token.get_secret_value()
    except AttributeError:
        _fail()

    provided = credentials.credentials if credentials else ""

    if not provided:
        _fail()

    # Constant-time comparison — prevents timing attacks
    if not secrets.compare_digest(provided.encode(), expected.encode()):
        _fail()

    return AuthenticatedClient()
