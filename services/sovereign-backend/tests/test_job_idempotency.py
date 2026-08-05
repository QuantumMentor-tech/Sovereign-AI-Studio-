"""Tests for job submission idempotency."""
import uuid
import pytest


def req_id():
    return str(uuid.uuid4())


def test_same_request_id_returns_same_job(client, auth_header):
    rid = req_id()
    body = {"client_request_id": rid, "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}}
    r1 = client.post("/api/v1/jobs", json=body, headers=auth_header)
    r2 = client.post("/api/v1/jobs", json=body, headers=auth_header)
    assert r1.status_code == 202
    assert r2.status_code == 202
    assert r1.json()["job_id"] == r2.json()["job_id"]


def test_same_request_id_different_task_returns_409(client, auth_header):
    rid = req_id()
    body1 = {"client_request_id": rid, "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}}
    body2 = {"client_request_id": rid, "task_type": "diagnostics.backend-self-check", "task_version": "2.0", "parameters": {}}
    client.post("/api/v1/jobs", json=body1, headers=auth_header)
    resp = client.post("/api/v1/jobs", json=body2, headers=auth_header)
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "idempotency_conflict"
