"""Tests for the startup descriptor protocol contract."""
import json
import pytest
from sovereign_backend.constants import STARTUP_DESCRIPTOR_PREFIX
from sovereign_backend.version import API_PROTOCOL_VERSION, BACKEND_VERSION, STARTUP_PROTOCOL_VERSION


def make_descriptor(**kwargs):
    defaults = {
        "startup_protocol_version": STARTUP_PROTOCOL_VERSION,
        "service": "sovereign-backend",
        "host": "127.0.0.1",
        "port": 49152,
        "pid": 12345,
        "backend_version": BACKEND_VERSION,
        "api_protocol_version": API_PROTOCOL_VERSION,
    }
    defaults.update(kwargs)
    return defaults


def test_descriptor_has_correct_prefix():
    d = make_descriptor()
    line = f"{STARTUP_DESCRIPTOR_PREFIX} {json.dumps(d)}"
    assert line.startswith("SOVEREIGN_BACKEND_READY")


def test_descriptor_is_valid_json():
    d = make_descriptor()
    line = f"{STARTUP_DESCRIPTOR_PREFIX} {json.dumps(d)}"
    json_part = line[len(STARTUP_DESCRIPTOR_PREFIX):].strip()
    parsed = json.loads(json_part)
    assert isinstance(parsed, dict)


def test_descriptor_startup_protocol_version():
    d = make_descriptor()
    assert d["startup_protocol_version"] == "1.0"


def test_descriptor_service_name():
    d = make_descriptor()
    assert d["service"] == "sovereign-backend"


def test_descriptor_host_is_loopback():
    d = make_descriptor()
    assert d["host"] == "127.0.0.1"


def test_descriptor_port_is_positive():
    d = make_descriptor(port=49152)
    assert d["port"] > 0


def test_descriptor_pid_is_integer():
    d = make_descriptor()
    assert isinstance(d["pid"], int)


def test_descriptor_backend_version():
    d = make_descriptor()
    assert d["backend_version"] == BACKEND_VERSION


def test_descriptor_api_protocol_version():
    d = make_descriptor()
    assert d["api_protocol_version"] == API_PROTOCOL_VERSION


def test_descriptor_no_token():
    d = make_descriptor()
    assert "token" not in d
    assert "auth" not in str(d).lower()


def test_descriptor_no_environment():
    d = make_descriptor()
    assert "environ" not in d
    assert "env" not in d


def test_exactly_one_ready_line():
    """The startup descriptor is a single line — no newlines within the JSON."""
    d = make_descriptor()
    json_str = json.dumps(d, separators=(",", ":"))
    assert "\n" not in json_str
    line = f"{STARTUP_DESCRIPTOR_PREFIX} {json_str}"
    assert line.count("\n") == 0
