"""Hardware service tests — Step 31."""
import asyncio
import pytest
from unittest.mock import patch, MagicMock
from sovereign_backend.hardware.service import HardwareService
from sovereign_backend.hardware.cache import HardwareCache


@pytest.mark.asyncio
async def test_service_returns_snapshot():
    svc = HardwareService()
    result = await svc.get_capabilities()
    assert result.snapshot is not None
    assert result.snapshot.snapshot_revision >= 1
    assert result.snapshot.platform in ("windows", "linux", "darwin", "win32")


@pytest.mark.asyncio
async def test_service_caches_result():
    cache = HardwareCache(ttl_seconds=60)
    svc = HardwareService(cache=cache)
    r1 = await svc.get_capabilities()
    r2 = await svc.get_capabilities()
    assert r2.from_cache is True
    assert r1.snapshot.snapshot_revision == r2.snapshot.snapshot_revision


@pytest.mark.asyncio
async def test_service_refresh_clears_cache():
    cache = HardwareCache(ttl_seconds=60)
    svc = HardwareService(cache=cache)
    r1 = await svc.get_capabilities()
    svc.clear_cache()
    r2 = await svc.get_capabilities()
    assert r2.from_cache is False
    # Revision should be higher after refresh
    assert r2.snapshot.snapshot_revision > r1.snapshot.snapshot_revision


@pytest.mark.asyncio
async def test_service_snapshot_has_no_pii():
    """Snapshot must pass privacy check."""
    from sovereign_backend.hardware.privacy import assert_no_pii
    svc = HardwareService()
    result = await svc.get_capabilities()
    snap_dict = result.snapshot.model_dump()
    violations = assert_no_pii(snap_dict)
    assert violations == [], f"PII found: {violations}"


@pytest.mark.asyncio
async def test_service_cpu_execution_possible():
    """cpu_execution_possible should be True when CPU detection succeeds."""
    svc = HardwareService()
    result = await svc.get_capabilities()
    assert result.snapshot.runtime_hints.cpu_execution_possible is True


@pytest.mark.asyncio
async def test_service_no_model_runtime():
    """model_runtime_installed and local_inference_ready must be False in Step 31."""
    svc = HardwareService()
    result = await svc.get_capabilities()
    rh = result.snapshot.runtime_hints
    assert rh.model_runtime_installed is False
    assert rh.local_inference_ready is False


@pytest.mark.asyncio
async def test_service_resource_tier_not_unknown():
    """Resource tier should be classifiable when memory is detected."""
    svc = HardwareService()
    result = await svc.get_capabilities()
    # On the test machine, memory should be detectable
    if result.snapshot.memory.total_bytes:
        assert result.snapshot.resource_tier != "unknown"


@pytest.mark.asyncio
async def test_service_warnings_bounded():
    """Warnings list must not be unbounded."""
    svc = HardwareService()
    result = await svc.get_capabilities()
    assert len(result.snapshot.warnings) <= 20


@pytest.mark.asyncio
async def test_service_devices_bounded():
    """Devices list must be bounded."""
    svc = HardwareService()
    result = await svc.get_capabilities()
    assert len(result.snapshot.devices) <= 8
