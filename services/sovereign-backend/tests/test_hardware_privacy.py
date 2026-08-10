"""Hardware privacy boundary tests — Step 31."""
import pytest
from sovereign_backend.hardware.privacy import assert_no_pii, BLOCKED_FIELDS


def test_clean_snapshot_passes():
    snap = {
        "snapshot_revision": 1,
        "platform": "linux",
        "cpu": {
            "architecture": "x86_64",
            "vendor": "Intel",
            "logical_core_count": 8,
        },
        "memory": {"total_bytes": 16 * 1024**3},
        "devices": [{"device_id": "gpu-0", "name": "RTX 3090"}],
    }
    violations = assert_no_pii(snap)
    assert violations == [], f"Unexpected violations: {violations}"


def test_hostname_blocked():
    snap = {"hostname": "my-machine"}
    violations = assert_no_pii(snap)
    assert any("hostname" in v for v in violations)


def test_username_blocked():
    snap = {"cpu": {"username": "john"}}
    violations = assert_no_pii(snap)
    assert any("username" in v for v in violations)


def test_serial_blocked():
    snap = {"device": {"serial": "ABC123456"}}
    violations = assert_no_pii(snap)
    assert any("serial" in v for v in violations)


def test_mac_address_pattern_blocked():
    snap = {"network": "00:11:22:33:44:55"}
    violations = assert_no_pii(snap)
    assert len(violations) > 0


def test_ip_address_pattern_blocked():
    snap = {"address": "192.168.1.100"}
    violations = assert_no_pii(snap)
    assert len(violations) > 0


def test_windows_drive_path_blocked():
    snap = {"path": "C:\\Users\\john\\data"}
    violations = assert_no_pii(snap)
    assert len(violations) > 0


def test_unix_home_path_blocked():
    snap = {"path": "/home/john/.config"}
    violations = assert_no_pii(snap)
    assert len(violations) > 0


def test_blocked_fields_set_contains_required():
    required = {
        "hostname", "username", "machine_guid", "serial", "uuid",
        "mac_address", "ip_address", "mount_path",
    }
    assert required.issubset(BLOCKED_FIELDS)


def test_nested_blocked_field():
    snap = {"hardware": {"cpu": {"machine_guid": "some-guid"}}}
    violations = assert_no_pii(snap)
    assert any("machine_guid" in v for v in violations)


def test_device_id_synthetic_ok():
    """Session-local synthetic device IDs like 'gpu-0' must pass."""
    snap = {"devices": [{"device_id": "gpu-0"}]}
    violations = assert_no_pii(snap)
    assert violations == []
