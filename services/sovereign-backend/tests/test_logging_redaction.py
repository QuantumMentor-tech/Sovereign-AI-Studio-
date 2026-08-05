"""Tests for log secret redaction."""
import pytest
from sovereign_backend.observability.redaction import redact_dict, redact_value, REDACTED


def test_redacts_authorization_key():
    d = {"Authorization": "Bearer secret-token"}
    result = redact_dict(d)
    assert result["Authorization"] == REDACTED


def test_redacts_token_key():
    d = {"token": "my-secret-token"}
    result = redact_dict(d)
    assert result["token"] == REDACTED


def test_redacts_secret_key():
    d = {"secret": "top-secret"}
    result = redact_dict(d)
    assert result["secret"] == REDACTED


def test_redacts_password_key():
    d = {"password": "hunter2"}
    result = redact_dict(d)
    assert result["password"] == REDACTED


def test_redacts_api_key():
    d = {"api_key": "sk-abc123"}
    result = redact_dict(d)
    assert result["api_key"] == REDACTED


def test_redacts_cookie_key():
    d = {"cookie": "session=abc"}
    result = redact_dict(d)
    assert result["cookie"] == REDACTED


def test_preserves_safe_keys():
    d = {"status": "ok", "service": "sovereign"}
    result = redact_dict(d)
    assert result["status"] == "ok"
    assert result["service"] == "sovereign"


def test_nested_dict_redaction():
    d = {"headers": {"Authorization": "Bearer secret", "Content-Type": "application/json"}}
    result = redact_dict(d)
    assert result["headers"]["Authorization"] == REDACTED
    assert result["headers"]["Content-Type"] == "application/json"


def test_nested_list_redaction():
    data = [{"token": "abc"}, {"safe": "value"}]
    result = redact_dict(data)
    assert result[0]["token"] == REDACTED
    assert result[1]["safe"] == "value"


def test_case_insensitive_matching():
    d = {"TOKEN": "value", "Authorization": "Bearer x"}
    result = redact_dict(d)
    assert result["TOKEN"] == REDACTED
    assert result["Authorization"] == REDACTED


def test_unknown_object_type_does_not_raise():
    # Should not raise on non-dict, non-list
    result = redact_dict(42)
    assert result == 42


def test_redact_value_truncates_long_strings():
    long_val = "x" * 600
    result = redact_value("safe_key", long_val)
    assert len(result) < 600
    assert "truncated" in result
