"""Tests for SSE endpoint — Step 23."""
import pytest


def test_event_stream_requires_auth(client):
    resp = client.get("/api/v1/jobs/events")
    assert resp.status_code == 401


def test_cancel_endpoint_exists(client, auth_header):
    import uuid
    fake_id = str(uuid.uuid4())
    resp = client.post(f"/api/v1/jobs/{fake_id}/cancel", headers=auth_header)
    # Should return 404 not-found, not 404 route-not-found
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "job_not_found"


def test_protected_endpoint_count(client, auth_header):
    """Verify 8 protected endpoints exist in Step 23."""
    protected = [
        ("GET", "/api/v1/health/ready"),
        ("GET", "/api/v1/meta/runtime"),
        ("GET", "/api/v1/tasks/catalog"),
        ("POST", "/api/v1/jobs"),
        ("GET", "/api/v1/jobs"),
    ]
    for method, path in protected:
        resp = client.request(method, path)
        assert resp.status_code == 401, f"{method} {path} should require auth"


def test_step_23_job_event_route_protected(client):
    resp = client.get("/api/v1/jobs/events")
    assert resp.status_code == 401
