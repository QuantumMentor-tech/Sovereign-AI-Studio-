"""Tests for the job submission endpoint."""
import uuid
import pytest


def req_id():
    return str(uuid.uuid4())


def test_submit_requires_auth(client):
    body = {"client_request_id": req_id(), "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}}
    resp = client.post("/api/v1/jobs", json=body)
    assert resp.status_code == 401


def test_submit_valid_job(client, auth_header):
    body = {"client_request_id": req_id(), "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}}
    resp = client.post("/api/v1/jobs", json=body, headers=auth_header)
    assert resp.status_code == 202
    data = resp.json()
    assert "job_id" in data
    assert data["state"] in ("queued", "running", "succeeded")


def test_submit_unknown_task(client, auth_header):
    body = {"client_request_id": req_id(), "task_type": "missing.task", "task_version": "1.0", "parameters": {}}
    resp = client.post("/api/v1/jobs", json=body, headers=auth_header)
    assert resp.status_code == 422
    assert resp.json()["error"]["code"] == "task_not_found"


def test_submit_invalid_request_id(client, auth_header):
    body = {"client_request_id": "not-a-uuid", "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}}
    resp = client.post("/api/v1/jobs", json=body, headers=auth_header)
    assert resp.status_code == 422


def test_submit_extra_fields_rejected(client, auth_header):
    body = {"client_request_id": req_id(), "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}, "extra": "bad"}
    resp = client.post("/api/v1/jobs", json=body, headers=auth_header)
    assert resp.status_code == 422
