"""Tests for the task catalog endpoint."""
import pytest


def test_catalog_requires_auth(client):
    resp = client.get("/api/v1/tasks/catalog")
    assert resp.status_code == 401


def test_catalog_returns_tasks(client, auth_header):
    resp = client.get("/api/v1/tasks/catalog", headers=auth_header)
    assert resp.status_code == 200
    data = resp.json()
    assert "tasks" in data
    assert len(data["tasks"]) >= 1  # updated in Step 32


def test_catalog_task_fields(client, auth_header):
    resp = client.get("/api/v1/tasks/catalog", headers=auth_header)
    task = resp.json()["tasks"][0]
    assert task["task_type"] == "diagnostics.backend-self-check"
    assert task["task_version"] == "1.0"
    assert "display_name" in task
    assert "timeout_seconds" in task
    # Must not expose handler
    assert "handler" not in task
