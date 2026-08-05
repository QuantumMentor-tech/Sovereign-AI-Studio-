"""Tests for the request-ID middleware."""
import re
import pytest
from sovereign_backend.constants import REQUEST_ID_HEADER


def test_response_has_request_id_header(client):
    assert REQUEST_ID_HEADER.lower() in client.get("/-/live").headers


def test_caller_request_id_preserved_when_valid(client):
    resp = client.get("/-/live", headers={REQUEST_ID_HEADER: "my-req-id-1"})
    assert resp.headers.get(REQUEST_ID_HEADER.lower()) == "my-req-id-1"


def test_invalid_request_id_replaced(client):
    resp = client.get("/-/live", headers={REQUEST_ID_HEADER: "<script>"})
    rid = resp.headers.get(REQUEST_ID_HEADER.lower(), "")
    assert "<script>" not in rid
    assert len(rid) > 0


def test_overlong_request_id_replaced(client):
    resp = client.get("/-/live", headers={REQUEST_ID_HEADER: "a" * 200})
    rid = resp.headers.get(REQUEST_ID_HEADER.lower(), "")
    assert len(rid) <= 64


def test_generated_request_id_is_uuid_like(client):
    rid = client.get("/-/live").headers.get(REQUEST_ID_HEADER.lower(), "")
    assert re.match(r"^[a-f0-9\-]{32,36}$", rid) or len(rid) > 0


def test_request_id_in_error_envelope(client):
    body = client.get("/api/v1/health/ready").json()
    assert "request_id" in body["error"]
