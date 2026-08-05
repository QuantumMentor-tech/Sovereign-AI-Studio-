"""
FastAPI application lifespan manager.
Handles startup validation and graceful shutdown.
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator, TYPE_CHECKING

from fastapi import FastAPI

if TYPE_CHECKING:
    from sovereign_backend.config import BackendSettings

logger = logging.getLogger(__name__)

__all__ = ["make_lifespan"]


def make_lifespan(settings: "BackendSettings"):
    """
    Create a lifespan context manager for the given settings.
    The bound address is patched into state after socket binding in server.py.
    """

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        from sovereign_backend.state import ServiceState

        state: ServiceState = app.state.service_state

        # --- Startup ---------------------------------------------------------
        logger.info(
            '{"event": "service_starting", "service": "sovereign-backend", '
            '"backend_version": "%s"}',
            state.backend_version,
        )

        # Validate loopback constraint
        if settings.host != "127.0.0.1":
            state.mark_failed()
            raise RuntimeError(
                f"Startup refused: host must be 127.0.0.1, got {settings.host!r}"
            )

        # Confirm token is configured (already validated in load_settings but belt-and-suspenders)
        try:
            raw = settings.auth_token.get_secret_value()
            if not raw or len(raw) < 32:
                raise ValueError("Token too short")
        except Exception:
            state.mark_failed()
            raise RuntimeError("Startup refused: authentication token is not properly configured")

        # State will be marked ready by server.py after socket is bound
        logger.info(
            '{"event": "service_lifespan_ready", "service": "sovereign-backend"}'
        )

        yield

        # --- Shutdown --------------------------------------------------------
        state.mark_stopping()
        logger.info(
            '{"event": "service_stopping", "service": "sovereign-backend"}'
        )

        # Safe cleanup (no database, no model, no background workers in Step 19)
        state.mark_stopped()
        logger.info(
            '{"event": "service_stopped", "service": "sovereign-backend"}'
        )

    return lifespan
