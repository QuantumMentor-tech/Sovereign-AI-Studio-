"""Tests for the normalized API error contract."""
import pytest


def test_401_has_error_envelope(client):
    body = client.get("/api/v1/health/ready").json()
    assert "error" in body
    assert "code" in body["error"]
    assert "message" in body["error"]


def test_404_has_error_envelope(client):
    resp = client.get("/-/does-not-exist-at-all")
    assert resp.status_code == 404
    assert "error" in resp.json()


def test_401_error_code(client):
    assert client.get("/api/v1/health/ready").json()["error"]["code"] == "authentication_failed"


def test_404_error_code(client):
    assert client.get("/-/does-not-exist-at-all").json()["error"]["code"] == "not_found"


def test_error_has_request_id(client):
    body = client.get("/api/v1/health/ready").json()
    assert "request_id" in body["error"]


def test_error_no_stack_trace(client):
    body = str(client.get("/api/v1/health/ready").json())
    assert "Traceback" not in body
    assert "File " not in body


def test_error_no_python_exception_class(client):
    assert "HTTPException" not in str(client.get("/api/v1/health/ready").json())


def test_stable_error_codes():
    from sovereign_backend.errors.codes import (
        ERR_AUTHENTICATION_FAILED, ERR_NOT_FOUND, ERR_VALIDATION_FAILED,
        ERR_REQUEST_TOO_LARGE, ERR_HOST_NOT_ALLOWED, ERR_INTERNAL_ERROR,
        ERR_METHOD_NOT_ALLOWED, ERR_SERVICE_NOT_READY, ERR_INVALID_REQUEST,
    )
    codes = {
        ERR_AUTHENTICATION_FAILED, ERR_NOT_FOUND, ERR_VALIDATION_FAILED,
        ERR_REQUEST_TOO_LARGE, ERR_HOST_NOT_ALLOWED, ERR_INTERNAL_ERROR,
        ERR_METHOD_NOT_ALLOWED, ERR_SERVICE_NOT_READY, ERR_INVALID_REQUEST,
    }
    assert len(codes) == 9


def test_413_has_error_envelope(client, auth_header):
    resp = client.get(
        "/api/v1/health/ready",
        headers={**auth_header, "content-length": str(2 * 1024 * 1024)},
    )
    assert resp.status_code == 413
    assert resp.json()["error"]["code"] == "request_too_large"
