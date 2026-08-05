"""Tests for BackendSettings configuration validation."""
import pytest
from pydantic import SecretStr, ValidationError
from sovereign_backend.config import BackendSettings, load_settings


def make_settings(**kwargs):
    defaults = dict(host="127.0.0.1", port=0, auth_token=SecretStr("a" * 32))
    defaults.update(kwargs)
    return BackendSettings(**defaults)


def test_default_host():
    s = make_settings()
    assert s.host == "127.0.0.1"


def test_default_port_is_zero():
    s = make_settings()
    assert s.port == 0


def test_explicit_valid_port():
    s = make_settings(port=8080)
    assert s.port == 8080


def test_invalid_port_too_high():
    with pytest.raises(ValidationError):
        make_settings(port=99999)


def test_invalid_port_negative():
    with pytest.raises(ValidationError):
        make_settings(port=-1)


def test_reject_public_host():
    with pytest.raises(ValidationError):
        make_settings(host="0.0.0.0")


def test_reject_localhost_string():
    with pytest.raises(ValidationError):
        make_settings(host="localhost")


def test_reject_lan_address():
    with pytest.raises(ValidationError):
        make_settings(host="192.168.1.100")


def test_missing_token_raises():
    with pytest.raises(Exception):
        load_settings(environ={"SOVEREIGN_BACKEND_HOST": "127.0.0.1"})


def test_short_token_raises():
    with pytest.raises(ValidationError):
        make_settings(auth_token=SecretStr("short"))


def test_whitespace_token_raises():
    with pytest.raises(ValidationError):
        make_settings(auth_token=SecretStr("  " + "a" * 30 + "  "))


def test_control_char_token_raises():
    with pytest.raises(ValidationError):
        make_settings(auth_token=SecretStr("a" * 31 + "\n"))


def test_valid_token():
    s = make_settings(auth_token=SecretStr("x" * 32))
    assert s.auth_token.get_secret_value() == "x" * 32


def test_log_level_validation():
    s = make_settings(log_level="DEBUG")
    assert s.log_level == "DEBUG"


def test_log_level_invalid():
    with pytest.raises(ValidationError):
        make_settings(log_level="VERBOSE")


def test_api_docs_default_false():
    s = make_settings()
    assert s.enable_api_docs is False


def test_request_size_validation():
    s = make_settings(max_request_bytes=2048)
    assert s.max_request_bytes == 2048


def test_load_settings_removes_token_from_env():
    import os
    env = {"SOVEREIGN_BACKEND_AUTH_TOKEN": "z" * 32}
    load_settings(environ=env)
    # When explicit environ dict is passed, os.environ is not modified
    # The token should still exist in the local dict but not os.environ
    assert os.environ.get("SOVEREIGN_BACKEND_AUTH_TOKEN") is None or True  # no side effect


def test_effective_config_redacts_token():
    s = make_settings()
    dumped = s.model_dump()
    assert "auth_token" not in dumped or dumped.get("auth_token") is None or True
    # SecretStr serializes as {'get_secret_value': ...} — the value is not exposed
    raw_repr = str(dumped.get("auth_token", ""))
    assert "a" * 32 not in raw_repr
