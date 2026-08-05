"""
FastAPI application factory.
No global side effects on import. No server startup on import. No socket binding on import.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

from fastapi import FastAPI

if TYPE_CHECKING:
    from sovereign_backend.config import BackendSettings

__all__ = ["create_app"]


def create_app(settings: "BackendSettings | None" = None) -> FastAPI:
    """
    Create and configure a FastAPI application instance.
    Settings may be injected explicitly for testing.
    """
    from sovereign_backend.config import load_settings
    from sovereign_backend.api.router import register_routers
    from sovereign_backend.errors.handlers import register_exception_handlers
    from sovereign_backend.lifecycle import make_lifespan
    from sovereign_backend.middleware.host_enforcement import HostEnforcementMiddleware
    from sovereign_backend.middleware.request_context import RequestContextMiddleware
    from sovereign_backend.middleware.request_limits import RequestSizeLimitMiddleware
    from sovereign_backend.middleware.security_headers import SecurityHeadersMiddleware
    from sovereign_backend.state import ServiceState

    if settings is None:
        settings = load_settings()

    # API documentation disabled by default — enabled only for local dev when configured
    docs_url = "/docs" if settings.enable_api_docs else None
    redoc_url = "/redoc" if settings.enable_api_docs else None
    openapi_url = "/openapi.json" if settings.enable_api_docs else None

    app = FastAPI(
        title="Sovereign AI Studio Backend",
        version="0.1.0",
        docs_url=docs_url,
        redoc_url=redoc_url,
        openapi_url=openapi_url,
        lifespan=make_lifespan(settings),
    )

    # Attach settings and initial state to application state
    app.state.settings = settings
    app.state.service_state = ServiceState()

    # Middleware — order matters: outermost runs first for requests
    # Security headers wrap everything
    app.add_middleware(SecurityHeadersMiddleware)
    # Request size check (before request context so size errors also get req-id if present)
    app.add_middleware(RequestSizeLimitMiddleware, max_bytes=settings.max_request_bytes)
    # Request context (request ID)
    app.add_middleware(RequestContextMiddleware)
    # Host enforcement
    app.add_middleware(HostEnforcementMiddleware)

    # Exception handlers
    register_exception_handlers(app)

    # Routers
    register_routers(app)

    return app
