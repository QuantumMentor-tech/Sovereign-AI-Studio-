"""Tests for deep health check functions — Step 24."""
import pytest
from sovereign_backend.health.checks import compute_overall_status, run_all_checks
from sovereign_backend.health.models import ComponentHealth


def make_component(name: str, status: str) -> ComponentHealth:
    return ComponentHealth(name=name, status=status)  # type: ignore[arg-type]


def test_all_healthy_is_healthy():
    components = [
        make_component("backend-service", "healthy"),
        make_component("task-registry", "healthy"),
        make_component("job-manager", "healthy"),
        make_component("worker-pool", "healthy"),
    ]
    assert compute_overall_status(components) == "healthy"


def test_essential_unhealthy_makes_overall_unhealthy():
    components = [
        make_component("backend-service", "unhealthy"),
        make_component("task-registry", "healthy"),
        make_component("job-manager", "healthy"),
        make_component("worker-pool", "healthy"),
    ]
    assert compute_overall_status(components) == "unhealthy"


def test_nonessential_degraded_makes_overall_degraded():
    components = [
        make_component("backend-service", "healthy"),
        make_component("task-registry", "healthy"),
        make_component("job-manager", "healthy"),
        make_component("worker-pool", "healthy"),
        make_component("job-queue", "degraded"),
    ]
    assert compute_overall_status(components) == "degraded"


def test_not_configured_does_not_affect_health():
    components = [
        make_component("backend-service", "healthy"),
        make_component("task-registry", "healthy"),
        make_component("job-manager", "healthy"),
        make_component("worker-pool", "healthy"),
        make_component("database", "not-configured"),
        make_component("models", "not-configured"),
    ]
    assert compute_overall_status(components) == "healthy"


def test_run_all_checks_returns_components_and_metrics(test_app):
    components, metrics = run_all_checks(test_app)
    names = {c.name for c in components}
    # Essential components must be present
    assert "backend-service" in names
    assert "task-registry" in names
    assert "job-manager" in names
    assert "worker-pool" in names
    # Future not-configured components
    assert "database" in names
    # Metrics should have worker_count
    assert metrics.worker_count == 2


def test_run_all_checks_no_pid_in_metrics(test_app):
    _, metrics = run_all_checks(test_app)
    d = metrics.model_dump()
    for bad in ("pid", "port", "host", "token", "path"):
        assert bad not in d


def test_run_all_checks_fast(test_app):
    import time
    start = time.monotonic()
    run_all_checks(test_app)
    elapsed_ms = (time.monotonic() - start) * 1000
    assert elapsed_ms < 250, f"Health check too slow: {elapsed_ms:.0f}ms"
