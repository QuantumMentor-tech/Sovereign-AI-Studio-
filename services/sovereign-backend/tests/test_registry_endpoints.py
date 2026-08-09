"""Registry API endpoint authentication tests — Step 28."""
import pytest


def test_models_list_requires_auth(client):
    resp = client.get("/api/v1/registry/models?project_id=p1")
    assert resp.status_code == 401


def test_datasets_list_requires_auth(client):
    resp = client.get("/api/v1/registry/datasets?project_id=p1")
    assert resp.status_code == 401


def test_artifacts_list_requires_auth(client):
    resp = client.get("/api/v1/registry/artifacts?project_id=p1")
    assert resp.status_code == 401


def test_models_endpoint_registered(client, auth_header):
    resp = client.get("/api/v1/registry/models?project_id=p1", headers=auth_header)
    assert resp.status_code != 404


def test_datasets_endpoint_registered(client, auth_header):
    resp = client.get("/api/v1/registry/datasets?project_id=p1", headers=auth_header)
    assert resp.status_code != 404


def test_artifacts_endpoint_registered(client, auth_header):
    resp = client.get("/api/v1/registry/artifacts?project_id=p1", headers=auth_header)
    assert resp.status_code != 404


def test_no_delete_endpoint(client, auth_header):
    for path in ["/api/v1/registry/models/fake", "/api/v1/registry/datasets/fake", "/api/v1/registry/artifacts/fake"]:
        assert client.delete(path, headers=auth_header).status_code == 405


def test_api_response_has_no_source_path(client, auth_header):
    """registry responses must never include source_path."""
    resp = client.get("/api/v1/registry/models?project_id=p1", headers=auth_header)
    if resp.status_code == 200:
        text = resp.text
        assert "source_path" not in text
