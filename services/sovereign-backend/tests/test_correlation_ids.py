"""Tests for correlation ID generation and sanitization — Step 24."""
import pytest
from sovereign_backend.observability.correlation import (
    generate_correlation_id,
    sanitize_correlation_id,
    is_valid_correlation_id,
    CORRELATION_ID_HEADER,
)


def test_generate_is_uuid4():
    import uuid
    cid = generate_correlation_id()
    parsed = uuid.UUID(cid)
    assert parsed.version == 4


def test_generate_is_unique():
    ids = {generate_correlation_id() for _ in range(20)}
    assert len(ids) == 20


def test_valid_uuid4_accepted():
    valid = "550e8400-e29b-41d4-a716-446655440000"
    assert is_valid_correlation_id(valid) is True


def test_non_uuid_rejected():
    assert is_valid_correlation_id("not-a-uuid") is False


def test_empty_rejected():
    assert is_valid_correlation_id("") is False


def test_none_rejected():
    assert is_valid_correlation_id(None) is False


def test_sanitize_accepts_valid():
    valid = "550e8400-e29b-41d4-a716-446655440000"
    result = sanitize_correlation_id(valid)
    assert result == valid.lower()


def test_sanitize_generates_for_invalid():
    result = sanitize_correlation_id("bad-value")
    assert is_valid_correlation_id(result) is True


def test_sanitize_generates_for_none():
    result = sanitize_correlation_id(None)
    assert is_valid_correlation_id(result) is True


def test_header_name():
    assert CORRELATION_ID_HEADER == "X-Correlation-ID"


def test_correlation_in_request_context(client, auth_header):
    """Correlation ID is echoed in response header."""
    corr = "550e8400-e29b-41d4-a716-446655440000"
    resp = client.get("/api/v1/health/ready", headers={**auth_header, "X-Correlation-ID": corr})
    assert resp.headers.get("X-Correlation-ID", "").lower() == corr.lower()


def test_invalid_correlation_gets_new_id(client, auth_header):
    """Invalid correlation ID is replaced with a new UUID."""
    resp = client.get("/api/v1/health/ready", headers={**auth_header, "X-Correlation-ID": "bad!"})
    new_id = resp.headers.get("X-Correlation-ID", "")
    assert is_valid_correlation_id(new_id) is True
