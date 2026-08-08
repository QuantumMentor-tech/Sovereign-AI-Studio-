"""Aggregates all API routers — Step 26 (updated from Step 23)."""
from fastapi import FastAPI
from sovereign_backend.api.routes.health import liveness_router, readiness_router
from sovereign_backend.api.routes.metadata import metadata_router
from sovereign_backend.api.routes.tasks import tasks_router
from sovereign_backend.api.routes.jobs import jobs_router
from sovereign_backend.api.routes.job_events import job_events_router
from sovereign_backend.api.routes.health_details import health_details_router
from sovereign_backend.api.routes.profile import profile_router
from sovereign_backend.api.routes.preferences import preferences_router

__all__ = ["register_routers"]


def register_routers(app: FastAPI) -> None:
    """Register all route handlers on the application."""
    app.include_router(liveness_router)
    app.include_router(readiness_router)
    app.include_router(metadata_router)
    app.include_router(tasks_router)
    app.include_router(jobs_router)
    app.include_router(job_events_router)
    app.include_router(health_details_router)
    app.include_router(profile_router)
    app.include_router(preferences_router)
