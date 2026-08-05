"""Tests for security response headers."""
import pytest


def test_cache_control_no_store(client):
    assert client.get("/-/live").headers.get("cache-control") == "no-store"


def test_pragma_no_cache(client):
    assert client.get("/-/live").headers.get("pragma") == "no-cache"


def test_x_content_type_options(client):
    assert client.get("/-/live").headers.get("x-content-type-options") == "nosniff"


def test_x_frame_options(client):
    assert client.get("/-/live").headers.get("x-frame-options") == "DENY"


def test_referrer_policy(client):
    assert client.get("/-/live").headers.get("referrer-policy") == "no-referrer"


def test_no_permissive_cors_header(client):
    resp = client.get("/-/live", headers={"Origin": "http://example.com"})
    assert resp.headers.get("access-control-allow-origin") is None


def test_security_headers_on_error_response(client):
    resp = client.get("/api/v1/health/ready")
    assert resp.headers.get("x-content-type-options") == "nosniff"
    assert resp.headers.get("x-frame-options") == "DENY"


def test_security_headers_contain_no_secret(client, valid_token):
    for _name, value in client.get("/-/live").headers.items():
        assert valid_token not in value
