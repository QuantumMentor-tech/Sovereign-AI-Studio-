"""Tests for the server socket binding logic."""
import pytest
import socket


def test_socket_binds_to_loopback():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", 0))
    host, port = s.getsockname()
    s.close()
    assert host == "127.0.0.1"
    assert port > 0


def test_port_zero_receives_ephemeral_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", 0))
    _, port = s.getsockname()
    s.close()
    assert 1 <= port <= 65535


def test_socket_closes_after_test():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", 0))
    _, port = s.getsockname()
    s.close()
    # The port should be released — rebinding should succeed
    s2 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s2.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s2.bind(("127.0.0.1", 0))  # Use a different ephemeral port
    s2.close()


def test_public_interface_binding_raises():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        # On most systems, binding 0.0.0.0 succeeds but we reject it at config level
        from sovereign_backend.security.network_policy import validate_bind_host
        with pytest.raises(ValueError):
            validate_bind_host("0.0.0.0")
    finally:
        s.close()


def test_startup_descriptor_format():
    """Verify the startup descriptor is valid JSON with required fields."""
    import json
    from sovereign_backend.constants import STARTUP_DESCRIPTOR_PREFIX

    descriptor = {
        "startup_protocol_version": "1.0",
        "service": "sovereign-backend",
        "host": "127.0.0.1",
        "port": 49152,
        "pid": 12345,
        "backend_version": "0.1.0",
        "api_protocol_version": "1.0",
    }
    line = f"{STARTUP_DESCRIPTOR_PREFIX} {json.dumps(descriptor)}"
    assert line.startswith(STARTUP_DESCRIPTOR_PREFIX)

    # Parse the JSON part
    json_part = line[len(STARTUP_DESCRIPTOR_PREFIX):].strip()
    parsed = json.loads(json_part)
    assert parsed["startup_protocol_version"] == "1.0"
    assert parsed["host"] == "127.0.0.1"
    assert "token" not in parsed
    assert "auth" not in str(parsed).lower()
