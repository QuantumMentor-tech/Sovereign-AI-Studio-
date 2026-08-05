"""Tests for bearer token authentication."""
import inspect
import secrets
import pytest


def test_missing_auth_header_returns_401(client):
    resp = client.get("/api/v1/health/ready")
    assert resp.status_code == 401


def test_wrong_token_returns_401(client, wrong_token):
    resp = client.get("/api/v1/health/ready", headers={"Authorization": f"Bearer {wrong_token}"})
    assert resp.status_code == 401


def test_correct_token_returns_200(client, auth_header):
    resp = client.get("/api/v1/health/ready", headers=auth_header)
    assert resp.status_code == 200


def test_wrong_scheme_returns_401(client):
    resp = client.get("/api/v1/health/ready", headers={"Authorization": "Basic dXNlcjpwYXNz"})
    assert resp.status_code == 401


def test_empty_bearer_token_returns_401(client):
    resp = client.get("/api/v1/health/ready", headers={"Authorization": "Bearer "})
    assert resp.status_code == 401


def test_www_authenticate_header_on_401(client):
    resp = client.get("/api/v1/health/ready")
    assert "www-authenticate" in resp.headers
    assert "Bearer" in resp.headers["www-authenticate"]


def test_auth_failure_message_does_not_reveal_token(client, valid_token):
    resp = client.get("/api/v1/health/ready", headers={"Authorization": "Bearer wrong-token"})
    assert valid_token not in resp.text


def test_auth_failure_message_consistent(client, wrong_token):
    """Missing and wrong token return same message — non-enumerating."""
    resp_missing = client.get("/api/v1/health/ready")
    resp_wrong = client.get("/api/v1/health/ready", headers={"Authorization": f"Bearer {wrong_token}"})
    assert resp_missing.json()["error"]["message"] == resp_wrong.json()["error"]["message"]


def test_constant_time_comparison():
    assert hasattr(secrets, "compare_digest")
    from sovereign_backend.security import authentication
    src = inspect.getsource(authentication)
    assert "compare_digest" in src
