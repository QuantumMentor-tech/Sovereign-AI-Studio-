"""Tests for request-size protection."""
import pytest
from sovereign_backend.constants import REQUEST_ID_HEADER


def test_request_under_limit_passes(client, auth_header):
    assert client.get("/api/v1/health/ready", headers=auth_header).status_code == 200


def test_request_over_limit_returns_413(client, auth_header):
    resp = client.get("/api/v1/health/ready", headers={**auth_header, "content-length": str(2 * 1024 * 1024)})
    assert resp.status_code == 413


def test_413_has_correct_error_code(client, auth_header):
    resp = client.get("/api/v1/health/ready", headers={**auth_header, "content-length": str(2 * 1024 * 1024)})
    assert resp.json()["error"]["code"] == "request_too_large"


def test_malformed_content_length_returns_413(client, auth_header):
    resp = client.get("/api/v1/health/ready", headers={**auth_header, "content-length": "not-a-number"})
    assert resp.status_code == 413


def test_negative_content_length_returns_413(client, auth_header):
    resp = client.get("/api/v1/health/ready", headers={**auth_header, "content-length": "-100"})
    assert resp.status_code == 413


def test_413_has_request_id(client, auth_header):
    resp = client.get("/api/v1/health/ready", headers={**auth_header, "content-length": str(2 * 1024 * 1024)})
    assert REQUEST_ID_HEADER.lower() in resp.headers
