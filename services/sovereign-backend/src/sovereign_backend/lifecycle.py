"""
FastAPI application lifespan manager — Step 23 (updated from Step 22).
Handles startup validation, job-system initialization, and graceful shutdown.
Added: EventBroker creation and attachment.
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
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        from sovereign_backend.state import ServiceState
        from sovereign_backend.tasks.catalog import build_production_registry
        from sovereign_backend.jobs.manager import JobManager
        from sovereign_backend.jobs.worker_pool import WorkerPool
        from sovereign_backend.events.broker import EventBroker

        state: ServiceState = app.state.service_state

        logger.info(
            '{"event": "service_starting", "service": "sovereign-backend", "backend_version": "%s"}',
            state.backend_version,
        )

        if settings.host != "127.0.0.1":
            state.mark_failed()
            raise RuntimeError(f"Startup refused: host must be 127.0.0.1, got {settings.host!r}")

        try:
            raw = settings.auth_token.get_secret_value()
            if not raw or len(raw) < 32:
                raise ValueError("Token too short")
        except Exception:
            state.mark_failed()
            raise RuntimeError("Startup refused: authentication token is not properly configured")

        # Register token for redaction scanning (never logs the token itself)
        from sovereign_backend.observability.redaction import register_active_token
        register_active_token(settings.auth_token.get_secret_value())

        # Build event broker
        event_broker = EventBroker()
        app.state.event_broker = event_broker

        # Build job system (pass broker for event publishing)
        registry = build_production_registry()
        job_manager = JobManager(registry, broker=event_broker)
        worker_pool = WorkerPool(job_manager)

        # Attach to app state
        app.state.job_manager = job_manager
        app.state.worker_pool = worker_pool

        # Start workers and heartbeat
        await worker_pool.start()
        await event_broker.start_heartbeat()

        logger.info('{"event": "service_lifespan_ready", "service": "sovereign-backend"}')

        yield

        # --- Shutdown --------------------------------------------------------
        state.mark_stopping()
        logger.info('{"event": "service_stopping", "service": "sovereign-backend"}')

        # Stop heartbeat and event broker
        await event_broker.stop()
        app.state.event_broker = None

        # Shutdown job system
        job_manager.begin_shutdown()
        await job_manager.drain_queued_jobs()
        await worker_pool.stop()

        # Clear references
        app.state.job_manager = None
        app.state.worker_pool = None

        state.mark_stopped()
        logger.info('{"event": "service_stopped", "service": "sovereign-backend"}')

        # Clear token registry on shutdown
        from sovereign_backend.observability.redaction import clear_active_tokens
        clear_active_tokens()

    return lifespan
