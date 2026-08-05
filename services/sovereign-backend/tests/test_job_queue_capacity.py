"""Tests for queue capacity enforcement."""
import uuid
from unittest.mock import patch
import pytest


def req_id():
    return str(uuid.uuid4())


def test_queue_full_returns_429(client, auth_header, test_app):
    mgr = test_app.state.job_manager
    with patch.object(mgr._queue, 'full', return_value=True):
        body = {"client_request_id": req_id(), "task_type": "diagnostics.backend-self-check", "task_version": "1.0", "parameters": {}}
        resp = client.post("/api/v1/jobs", json=body, headers=auth_header)
        assert resp.status_code == 429
        assert resp.json()["error"]["code"] == "job_queue_full"
