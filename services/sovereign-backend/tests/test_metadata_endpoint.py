"""Tests for the runtime metadata endpoint."""
import os
import pytest


def test_metadata_requires_auth(client):
    assert client.get("/api/v1/meta/runtime").status_code == 401


def test_metadata_returns_service_name(client, auth_header):
    assert client.get("/api/v1/meta/runtime", headers=auth_header).json()["service"] == "sovereign-backend"


def test_metadata_returns_backend_version(client, auth_header):
    assert client.get("/api/v1/meta/runtime", headers=auth_header).json()["backend_version"] == "0.1.0"


def test_metadata_returns_api_protocol_version(client, auth_header):
    assert client.get("/api/v1/meta/runtime", headers=auth_header).json()["api_protocol_version"] == "1.0"


def test_metadata_has_python_version(client, auth_header):
    assert "python_version" in client.get("/api/v1/meta/runtime", headers=auth_header).json()


def test_metadata_has_process_id(client, auth_header):
    assert isinstance(client.get("/api/v1/meta/runtime", headers=auth_header).json()["process_id"], int)


def test_metadata_capabilities_truthful(client, auth_header):
    caps = client.get("/api/v1/meta/runtime", headers=auth_header).json()["capabilities"]
    assert caps["database"] == "not-configured"
    assert caps["models"] == "not-configured"
    assert caps["providers"] == "disabled"
    assert caps["agents"] == "not-configured"
    assert caps["tools"] == "not-configured"
    assert caps["memory"] == "not-configured"


def test_metadata_no_token(client, auth_header):
    body = str(client.get("/api/v1/meta/runtime", headers=auth_header).json())
    assert "token" not in body.lower()
    assert "secret" not in body.lower()


def test_metadata_no_environment_dump(client, auth_header):
    body = client.get("/api/v1/meta/runtime", headers=auth_header).json()
    assert "environ" not in body
    assert "env" not in body


def test_metadata_no_home_directory(client, auth_header):
    home = os.path.expanduser("~")
    assert home not in str(client.get("/api/v1/meta/runtime", headers=auth_header).json())


def test_metadata_no_process_args(client, auth_header):
    body = client.get("/api/v1/meta/runtime", headers=auth_header).json()
    assert "argv" not in body
    assert "args" not in body
