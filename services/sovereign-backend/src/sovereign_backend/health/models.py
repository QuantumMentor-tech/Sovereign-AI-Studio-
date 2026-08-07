"""
Deep health models — Step 24.
Strict Pydantic models. No paths, no PID, no token, no port, no host.
"""
from __future__ import annotations
from typing import Any, Literal
from pydantic import BaseModel, Field

__all__ = [
    "HealthStatus",
    "ComponentHealth",
    "SafeHealthMetrics",
    "DeepHealthResponse",
]

HealthStatus = Literal["healthy", "degraded", "unhealthy", "unavailable", "not-configured"]


class ComponentHealth(BaseModel):
    model_config = {"extra": "forbid", "frozen": True}
    name: str
    status: HealthStatus
    message: str | None = None


class SafeHealthMetrics(BaseModel):
    """Safe observable metrics — no PID, port, host, path, or secrets."""
    model_config = {"extra": "forbid", "frozen": True}
    uptime_seconds: float | None = None
    worker_count: int | None = None
    active_workers: int | None = None
    queued_jobs: int | None = None
    running_jobs: int | None = None
    queue_capacity: int | None = None
    queue_utilization_pct: float | None = None
    retained_jobs: int | None = None
    event_history_count: int | None = None
    event_history_capacity: int | None = None
    active_event_subscribers: int | None = None
    logging_emitter_status: str | None = None


class DeepHealthResponse(BaseModel):
    """Full deep-health response. Returned from GET /api/v1/health/details."""
    model_config = {"extra": "forbid"}
    overall_status: HealthStatus
    checked_at: str
    backend_version: str
    components: list[ComponentHealth]
    metrics: SafeHealthMetrics
