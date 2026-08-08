"""Workspace API endpoint tests — Step 27."""
import pytest


def test_workspace_endpoints_require_auth(client):
    assert client.get("/api/v1/workspaces/selection").status_code == 401
    assert client.get("/api/v1/projects/fake/workspaces").status_code == 401


def test_no_delete_endpoint(client, auth_header):
    resp = client.delete("/api/v1/workspaces/fake-id", headers=auth_header)
    assert resp.status_code == 405


def test_selection_endpoint_registered(client, auth_header):
    resp = client.get("/api/v1/workspaces/selection", headers=auth_header)
    assert resp.status_code != 404
