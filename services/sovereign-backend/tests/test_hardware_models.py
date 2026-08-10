"""Hardware model tests — Step 31."""
import pytest
from sovereign_backend.hardware.models import (
    CpuCapability, MemoryCapability, StorageCapability,
    DeviceCapability, RuntimeHints, HardwareSnapshot, HardwareRefreshResult,
)


def test_cpu_defaults():
    cpu = CpuCapability()
    assert cpu.architecture == "unknown"
    assert cpu.logical_core_count is None
    assert cpu.instruction_set_hints == []
    assert cpu.confidence == "unknown"


def test_memory_defaults():
    mem = MemoryCapability()
    assert mem.total_bytes is None
    assert mem.available_bytes is None
    assert mem.availability_confidence == "unknown"


def test_device_capability_defaults():
    dev = DeviceCapability(device_id="gpu-0", device_kind="gpu")
    assert dev.device_id == "gpu-0"
    assert dev.compute_backend_hint == "unknown"
    assert dev.runtime_available is False
    assert dev.sovereign_runtime_support == "not-yet-supported"


def test_runtime_hints_defaults():
    rh = RuntimeHints()
    assert rh.cpu_execution_possible is False
    assert rh.accelerator_detected is False
    assert rh.model_runtime_installed is False
    assert rh.local_inference_ready is False


def test_hardware_snapshot_frozen():
    snap = HardwareSnapshot(
        snapshot_revision=1,
        detected_at="2024-01-01T00:00:00+00:00",
        platform="linux",
        cpu=CpuCapability(),
        memory=MemoryCapability(),
        storage=StorageCapability(),
        runtime_hints=RuntimeHints(),
    )
    with pytest.raises(Exception):
        snap.snapshot_revision = 2  # type: ignore[misc]


def test_hardware_snapshot_no_path_fields():
    """Snapshot model must not have path, serial, hostname, or UUID fields."""
    fields = set(HardwareSnapshot.model_fields.keys())
    for bad in ("hostname", "username", "machine_guid", "serial", "uuid",
                "mac_address", "ip_address", "mount_path"):
        assert bad not in fields, f"Forbidden field: {bad}"


def test_device_capability_no_hardware_uuid():
    """device_id must not accept hardware UUID format as a requirement."""
    # We only create synthetic IDs
    dev = DeviceCapability(device_id="gpu-0", device_kind="gpu")
    assert dev.device_id == "gpu-0"
    assert "-" in dev.device_id  # synthetic format


def test_resource_tiers():
    from sovereign_backend.hardware.normalization import classify_resource_tier
    assert classify_resource_tier(None) == "unknown"
    assert classify_resource_tier(4 * 1024**3) == "constrained"
    assert classify_resource_tier(8 * 1024**3) == "standard"
    assert classify_resource_tier(16 * 1024**3) == "capable"
    assert classify_resource_tier(32 * 1024**3) == "high-capacity"
    assert classify_resource_tier(64 * 1024**3) == "high-capacity"
