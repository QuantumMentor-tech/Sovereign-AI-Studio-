"""Tests for the host enforcement policy."""
import pytest
from starlette.testclient import TestClient


def test_approved_loopback_host(test_app):
    with TestClient(test_app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1"}) as c:
        assert c.get("/-/live").status_code == 200


def test_approved_loopback_host_with_port(test_app):
    with TestClient(test_app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1:8000"}) as c:
        assert c.get("/-/live").status_code == 200


def test_reject_localhost_host(test_app):
    with TestClient(test_app, base_url="http://127.0.0.1", headers={"Host": "localhost"}, raise_server_exceptions=False) as c:
        resp = c.get("/-/live")
    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "host_not_allowed"


def test_reject_external_host(test_app):
    with TestClient(test_app, base_url="http://127.0.0.1", headers={"Host": "example.com"}, raise_server_exceptions=False) as c:
        assert c.get("/-/live").status_code == 400


def test_reject_lan_address(test_app):
    with TestClient(test_app, base_url="http://127.0.0.1", headers={"Host": "192.168.1.1"}, raise_server_exceptions=False) as c:
        assert c.get("/-/live").status_code == 400


def test_network_policy_validate_bind_host_rejects_public():
    from sovereign_backend.security.network_policy import validate_bind_host
    with pytest.raises(ValueError):
        validate_bind_host("0.0.0.0")


def test_network_policy_validate_bind_host_accepts_loopback():
    from sovereign_backend.security.network_policy import validate_bind_host
    validate_bind_host("127.0.0.1")  # should not raise
