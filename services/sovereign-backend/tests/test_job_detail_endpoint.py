"""Tests for the job detail endpoint."""
import uuid
import pytest


def req_id():
    return str(uuid.uuid4())


def test_get_job_requires_auth(client, auth_header):
    body = {"client_request_id": req_id(), "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}}
    resp = client.post("/api/v1/jobs", json=body, headers=auth_header)
    job_id = resp.json()["job_id"]
    resp2 = client.get(f"/api/v1/jobs/{job_id}")
    assert resp2.status_code == 401


def test_get_existing_job(client, auth_header):
    body = {"client_request_id": req_id(), "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}}
    resp = client.post("/api/v1/jobs", json=body, headers=auth_header)
    job_id = resp.json()["job_id"]
    resp2 = client.get(f"/api/v1/jobs/{job_id}", headers=auth_header)
    assert resp2.status_code == 200
    assert resp2.json()["job_id"] == job_id


def test_get_missing_job(client, auth_header):
    fake_id = str(uuid.uuid4())
    resp = client.get(f"/api/v1/jobs/{fake_id}", headers=auth_header)
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "job_not_found"


def test_get_invalid_uuid(client, auth_header):
    resp = client.get("/api/v1/jobs/not-valid-uuid", headers=auth_header)
    assert resp.status_code == 404
