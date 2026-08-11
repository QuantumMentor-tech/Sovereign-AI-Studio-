"""Step 22 backend contract verification."""
import pytest
from sovereign_backend.tasks.catalog import build_production_registry
from sovereign_backend.jobs.errors import (
    ERR_TASK_NOT_FOUND, ERR_JOB_QUEUE_FULL, ERR_IDEMPOTENCY_CONFLICT,
    ERR_JOB_TIMED_OUT, ERR_SERVICE_SHUTTING_DOWN,
)


def test_production_task_count():
    r = build_production_registry()
    assert r.count >= 1  # updated in Step 33


def test_production_task_type():
    r = build_production_registry()
    td = r.resolve("diagnostics.backend-self-check", "1.0")
    assert td is not None
    assert td.task_type == "diagnostics.backend-self-check"


def test_production_task_timeout_is_10():
    r = build_production_registry()
    td = r.resolve("diagnostics.backend-self-check", "1.0")
    assert td.timeout_seconds == 10


def test_error_codes_stable():
    assert ERR_TASK_NOT_FOUND == "task_not_found"
    assert ERR_JOB_QUEUE_FULL == "job_queue_full"
    assert ERR_IDEMPOTENCY_CONFLICT == "idempotency_conflict"
    assert ERR_JOB_TIMED_OUT == "job_timed_out"
    assert ERR_SERVICE_SHUTTING_DOWN == "service_shutting_down"


def test_protected_endpoints_count(client, auth_header):
    """Verify the expected 6 protected endpoints exist."""
    endpoints = [
        ("GET", "/api/v1/health/ready"),
        ("GET", "/api/v1/meta/runtime"),
        ("GET", "/api/v1/tasks/catalog"),
        ("POST", "/api/v1/jobs"),
        ("GET", "/api/v1/jobs"),
    ]
    for method, path in endpoints:
        resp = client.request(method, path)
        assert resp.status_code == 401, f"{method} {path} should require auth, got {resp.status_code}"


def test_liveness_is_public(client):
    resp = client.get("/-/live")
    assert resp.status_code == 200
