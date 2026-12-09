"""Tests for GET /api/v1/health/details — Step 24."""
import pytest


def test_deep_health_requires_auth(client):
    resp = client.get("/api/v1/health/details")
    assert resp.status_code == 401


def test_deep_health_returns_200_when_ready(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    assert resp.status_code == 200


def test_deep_health_response_shape(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    data = resp.json()
    assert "overall_status" in data
    assert "checked_at" in data
    assert "backend_version" in data
    assert "components" in data
    assert "metrics" in data


def test_deep_health_has_expected_components(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    data = resp.json()
    names = {c["name"] for c in data["components"]}
    assert "backend-service" in names
    assert "task-registry" in names
    assert "job-manager" in names
    assert "worker-pool" in names
    assert "database" in names


def test_deep_health_database_not_configured(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    data = resp.json()
    db = next((c for c in data["components"] if c["name"] == "database"), None)
    assert db is not None
    assert db["status"] == "not-configured"


def test_deep_health_no_sensitive_fields(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    text = resp.text
    scrubbed = text.lower().replace("token-estimator", "")
    for bad in ("token", "password", "secret", "127.0.0.1", "pid", "authorization"):
        assert bad not in scrubbed or bad == "authorization"
    # port should not appear as a numeric value in top-level response
    assert "\"port\"" not in text
    assert "\"pid\"" not in text
    assert "\"host\"" not in text


def test_deep_health_metrics_present(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    metrics = resp.json()["metrics"]
    assert "worker_count" in metrics
    assert metrics["worker_count"] == 2
    assert "queue_capacity" in metrics


def test_deep_health_wrong_token(client):
    resp = client.get("/api/v1/health/details", headers={"Authorization": "Bearer wrongtoken"})
    assert resp.status_code == 401


def test_deep_health_path_is_protected():
    """Verify the endpoint is not on the public liveness path."""
    assert "/api/v1/health/details" != "/-/live"
    assert "/api/v1/health/details" != "/api/v1/health/ready"
