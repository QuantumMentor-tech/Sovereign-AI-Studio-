"""Extended redaction tests — Step 24."""
import pytest
from sovereign_backend.observability.redaction import (
    redact_dict, redact_value, redact_string,
    register_active_token, clear_active_tokens, REDACTED,
)


def setup_function():
    clear_active_tokens()


def teardown_function():
    clear_active_tokens()


def test_token_key_redacted():
    assert redact_value("token", "abc123") == REDACTED


def test_password_key_redacted():
    assert redact_value("password", "secret") == REDACTED


def test_authorization_key_redacted():
    assert redact_value("authorization", "Bearer xyz") == REDACTED


def test_safe_key_not_redacted():
    result = redact_value("message", "hello world")
    assert result == "hello world"


def test_dict_recursive_redaction():
    data = {"token": "abc", "nested": {"secret": "xyz", "safe": "ok"}}
    result = redact_dict(data)
    assert result["token"] == REDACTED
    assert result["nested"]["secret"] == REDACTED
    assert result["nested"]["safe"] == "ok"


def test_list_recursive_redaction():
    data = [{"password": "p"}, {"safe": "s"}]
    result = redact_dict(data)
    assert result[0]["password"] == REDACTED
    assert result[1]["safe"] == "s"


def test_active_token_redacted_in_string():
    register_active_token("super-secret-token-value-12345")
    result = redact_string("Log message with super-secret-token-value-12345 in it")
    assert "super-secret-token-value-12345" not in result
    assert REDACTED in result


def test_active_token_too_short_ignored():
    # Tokens under 16 chars are not registered
    register_active_token("short")
    result = redact_string("short value in string")
    assert "short" in result  # Not redacted since token not registered


def test_max_length_truncation():
    long_val = "x" * 600
    result = redact_value("safe_field", long_val)
    assert len(result) < 600
    assert "truncated" in result


def test_case_insensitive_key():
    assert redact_value("TOKEN", "val") == REDACTED
    assert redact_value("Authorization", "Bearer x") == REDACTED


def test_depth_limit():
    # Should not raise; returns data at depth > 8
    data: dict = {}
    nested = data
    for _ in range(12):
        nested["child"] = {}
        nested = nested["child"]
    # Should not crash
    redact_dict(data)


def test_non_dict_passthrough():
    assert redact_dict(42) == 42
    assert redact_dict(3.14) == 3.14
    assert redact_dict(None) is None
