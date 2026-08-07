"""
Deep health service — Step 24.
Coordinates checks and builds the response. No external I/O.
"""
from __future__ import annotations
from datetime import datetime, timezone
from fastapi import FastAPI
from sovereign_backend.health.checks import run_all_checks, compute_overall_status
from sovereign_backend.health.models import DeepHealthResponse
from sovereign_backend.version import BACKEND_VERSION

__all__ = ["build_deep_health_response"]


def build_deep_health_response(app: FastAPI) -> DeepHealthResponse:
    """Run all checks and return a deep health response."""
    components, metrics = run_all_checks(app)
    overall = compute_overall_status(components)
    return DeepHealthResponse(
        overall_status=overall,
        checked_at=datetime.now(timezone.utc).isoformat(),
        backend_version=BACKEND_VERSION,
        components=components,
        metrics=metrics,
    )
