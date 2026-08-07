"""Tests for cancellation of queued jobs — Step 23."""
import uuid
import pytest


def req_id():
    return str(uuid.uuid4())


def test_cancel_queued_job(client, auth_header, job_manager):
    """Cancel a queued job before it starts (no workers active for this)."""
    # Create a job in the store manually (bypassing queue)
    from sovereign_backend.jobs.models import JobRecord, new_job_id
    record = JobRecord(
        job_id=new_job_id(),
        client_request_id=req_id(),
        task_type="diagnostics.backend-self-check",
        task_version="1.0",
        parameters={},
        timeout_seconds=10,
    )
    job_manager.store.add(record)
    # Job is queued — cancel it
    snapshot = job_manager.cancel_job(record.job_id)
    assert snapshot["state"] == "cancelled"


def test_cancel_nonexistent_job(client, auth_header):
    fake_id = str(uuid.uuid4())
    resp = client.post(f"/api/v1/jobs/{fake_id}/cancel", headers=auth_header)
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "job_not_found"


def test_cancel_requires_auth(client):
    fake_id = str(uuid.uuid4())
    resp = client.post(f"/api/v1/jobs/{fake_id}/cancel")
    assert resp.status_code == 401


def test_cancel_terminal_job_idempotent(client, auth_header, job_manager):
    from sovereign_backend.jobs.models import JobRecord, new_job_id
    record = JobRecord(
        job_id=new_job_id(),
        client_request_id=req_id(),
        task_type="diagnostics.backend-self-check",
        task_version="1.0",
        parameters={},
        timeout_seconds=10,
    )
    record.transition_running()
    record.transition_succeeded({"status": "passed"})
    job_manager.store.add(record)

    snap1 = job_manager.cancel_job(record.job_id)
    snap2 = job_manager.cancel_job(record.job_id)
    assert snap1["state"] == snap2["state"] == "succeeded"
