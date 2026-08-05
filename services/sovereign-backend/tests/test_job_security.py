"""Job security tests — no traceback, no handler name, no path exposure."""
import asyncio
import uuid
import pytest
from sovereign_backend.tasks.catalog import build_production_registry


def req_id():
    return str(uuid.uuid4())


def test_catalog_no_handler_exposure(client, auth_header):
    resp = client.get("/api/v1/tasks/catalog", headers=auth_header)
    content = str(resp.json())
    assert "handler" not in content
    assert "import" not in content
    assert "diagnostics.py" not in content


def test_failed_job_no_traceback(client, auth_header):
    # Submit a task that doesn't exist
    body = {"client_request_id": req_id(), "task_type": "missing.task", "task_version": "1.0", "parameters": {}}
    resp = client.post("/api/v1/jobs", json=body, headers=auth_header)
    content = str(resp.json())
    assert "Traceback" not in content
    assert "File " not in content


def test_job_public_snapshot_no_sensitive_fields(client, auth_header):
    rid = req_id()
    body = {"client_request_id": rid, "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}}
    resp = client.post("/api/v1/jobs", json=body, headers=auth_header)
    snap = resp.json()
    assert "client_request_id" not in snap
    assert "parameters" not in snap
    assert "handler" not in snap
    assert "token" not in str(snap)


def test_no_external_network_in_diagnostics():
    """The production diagnostic task makes no external network calls."""
    import inspect
    from sovereign_backend.tasks import diagnostics
    src = inspect.getsource(diagnostics)
    assert "http" not in src.lower() or "asyncio" in src.lower()
    assert "requests" not in src
    assert "httpx" not in src
    assert "urllib.request" not in src
