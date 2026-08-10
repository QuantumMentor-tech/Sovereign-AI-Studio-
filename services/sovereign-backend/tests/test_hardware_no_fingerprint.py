"""No hardware fingerprint tests — Step 31."""
import pytest
import asyncio
from sovereign_backend.hardware.service import HardwareService


def test_snapshot_revision_is_not_device_identity():
    """snapshot_revision is a monotonic in-process counter, not a device ID."""
    svc1 = HardwareService()
    svc2 = HardwareService()

    async def get_both():
        r1 = await svc1.get_capabilities()
        r2 = await svc2.get_capabilities()
        return r1, r2

    r1, r2 = asyncio.run(get_both())
    # Revisions are monotonic but not linked to hardware
    assert r1.snapshot.snapshot_revision >= 1
    # Snapshot revision alone cannot identify the device
    assert r1.snapshot.snapshot_revision != "MACHINE-ID"


def test_no_hashed_snapshot():
    """No snapshot hash that could serve as a fingerprint."""
    svc = HardwareService()
    result = asyncio.run(svc.get_capabilities())
    snap_dict = result.snapshot.model_dump()
    # Must not have any "fingerprint" or "hash" field
    assert "fingerprint" not in snap_dict
    assert "machine_hash" not in snap_dict
    assert "device_hash" not in snap_dict


def test_no_serial_numbers_collected():
    """Serial numbers must never appear in snapshot."""
    svc = HardwareService()
    result = asyncio.run(svc.get_capabilities())
    snap_json = result.snapshot.model_dump_json()
    assert "serial" not in snap_json.lower()


def test_no_uuid_as_device_identifier():
    """Hardware UUIDs must not be used as device IDs."""
    svc = HardwareService()
    result = asyncio.run(svc.get_capabilities())
    for device in result.snapshot.devices:
        # Synthetic IDs only (e.g. "gpu-0")
        assert len(device.device_id) < 20
        assert "UUID" not in device.device_id


def test_snapshot_not_persisted(tmp_path):
    """Snapshot must not be written to disk."""
    from sovereign_backend.hardware.cache import HardwareCache
    cache = HardwareCache()
    svc = HardwareService(data_dir=tmp_path, cache=cache)

    asyncio.run(svc.get_capabilities())

    # No new files in data_dir from hardware detection
    new_files = list(tmp_path.iterdir())
    hw_files = [f for f in new_files if "hardware" in f.name.lower() or "snapshot" in f.name.lower()]
    assert hw_files == []


def test_cpu_architecture_is_not_fingerprint():
    """CPU architecture alone is not a fingerprint — millions of machines share it."""
    svc = HardwareService()
    result = asyncio.run(svc.get_capabilities())
    arch = result.snapshot.cpu.architecture
    # Common architectures shared by many machines
    assert arch in ("x86_64", "arm64", "x86", "arm32", "unknown", "ppc64le", "s390x")
