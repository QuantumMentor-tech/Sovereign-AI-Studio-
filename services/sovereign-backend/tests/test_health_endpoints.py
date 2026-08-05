"""Tests for health endpoints."""
import pytest
from starlette.testclient import TestClient


def test_liveness_no_auth_required(client):
    assert client.get("/-/live").status_code == 200


def test_liveness_response_is_minimal(client):
    assert client.get("/-/live").json() == {"status": "alive"}


def test_liveness_contains_no_version(client):
    body = client.get("/-/live").json()
    assert "version" not in body
    assert "backend_version" not in body


def test_liveness_contains_no_port(client):
    assert "port" not in client.get("/-/live").json()


def test_liveness_contains_no_token_state(client):
    body = str(client.get("/-/live").json())
    assert "token" not in body.lower()


def test_readiness_requires_authentication(client):
    assert client.get("/api/v1/health/ready").status_code == 401


def test_readiness_returns_ready_after_startup(client, auth_header):
    resp = client.get("/api/v1/health/ready", headers=auth_header)
    assert resp.status_code == 200
    assert resp.json()["status"] == "ready"


def test_readiness_returns_service_name(client, auth_header):
    assert client.get("/api/v1/health/ready", headers=auth_header).json()["service"] == "sovereign-backend"


def test_readiness_returns_api_protocol_version(client, auth_header):
    assert client.get("/api/v1/health/ready", headers=auth_header).json()["api_protocol_version"] == "1.0"


def test_readiness_does_not_claim_database(client, auth_header):
    assert "database" not in str(client.get("/api/v1/health/ready", headers=auth_header).json())


def test_readiness_returns_503_when_not_ready(test_app, valid_token):
    test_app.state.service_state.is_ready = False
    test_app.state.service_state.status = "starting"
    with TestClient(test_app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1"}) as c:
        resp = c.get("/api/v1/health/ready", headers={"Authorization": f"Bearer {valid_token}"})
    assert resp.status_code == 503
    test_app.state.service_state.is_ready = True
    test_app.state.service_state.status = "ready"
