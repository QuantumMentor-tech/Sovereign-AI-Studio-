"""Tests for deep health Pydantic models — Step 24."""
import pytest
from sovereign_backend.health.models import (
    ComponentHealth, SafeHealthMetrics, DeepHealthResponse,
)


def test_component_health_healthy():
    c = ComponentHealth(name="backend-service", status="healthy")
    assert c.status == "healthy"
    assert c.message is None


def test_component_health_degraded():
    c = ComponentHealth(name="job-queue", status="degraded", message="70% full")
    assert c.message == "70% full"


def test_component_health_not_configured():
    c = ComponentHealth(name="database", status="not-configured")
    assert c.status == "not-configured"


def test_component_rejects_extra_fields():
    with pytest.raises(Exception):
        ComponentHealth(name="x", status="healthy", pid=1234)  # type: ignore


def test_safe_metrics_all_optional():
    m = SafeHealthMetrics()
    assert m.uptime_seconds is None
    assert m.worker_count is None


def test_safe_metrics_no_sensitive_fields():
    # SafeHealthMetrics must not have token, host, port, pid fields
    fields = SafeHealthMetrics.model_fields
    for bad in ("token", "host", "port", "pid", "path", "secret"):
        assert bad not in fields, f"SafeHealthMetrics must not have {bad}"


def test_deep_health_response_valid():
    r = DeepHealthResponse(
        overall_status="healthy",
        checked_at="2026-08-07T10:00:00+00:00",
        backend_version="0.1.0",
        components=[ComponentHealth(name="backend-service", status="healthy")],
        metrics=SafeHealthMetrics(worker_count=2),
    )
    assert r.overall_status == "healthy"
    assert len(r.components) == 1


def test_deep_health_no_pid_in_response():
    fields = DeepHealthResponse.model_fields
    for bad in ("pid", "port", "host", "token", "path"):
        assert bad not in fields
