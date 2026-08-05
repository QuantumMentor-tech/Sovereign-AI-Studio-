"""Tests for the job list endpoint."""
import uuid
import pytest


def req_id():
    return str(uuid.uuid4())


def test_list_requires_auth(client):
    resp = client.get("/api/v1/jobs")
    assert resp.status_code == 401


def test_list_empty(client, auth_header):
    resp = client.get("/api/v1/jobs", headers=auth_header)
    assert resp.status_code == 200
    data = resp.json()
    assert "jobs" in data
    assert "count" in data


def test_list_after_submission(client, auth_header):
    body = {"client_request_id": req_id(), "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}}
    client.post("/api/v1/jobs", json=body, headers=auth_header)
    resp = client.get("/api/v1/jobs", headers=auth_header)
    assert resp.status_code == 200
    assert resp.json()["count"] >= 1


def test_list_limit_enforced(client, auth_header):
    resp = client.get("/api/v1/jobs?limit=5", headers=auth_header)
    assert resp.status_code == 200


def test_list_invalid_limit(client, auth_header):
    resp = client.get("/api/v1/jobs?limit=100", headers=auth_header)
    # 100 > max 50 — should return 422
    assert resp.status_code == 422


def test_list_state_filter(client, auth_header):
    resp = client.get("/api/v1/jobs?state=queued", headers=auth_header)
    assert resp.status_code == 200


def test_list_invalid_state(client, auth_header):
    resp = client.get("/api/v1/jobs?state=invalid", headers=auth_header)
    assert resp.status_code == 400
