"""Hardware health component tests — Step 31."""
import pytest
from unittest.mock import MagicMock
from sovereign_backend.health.checks import _check_hardware_detection


def _make_app(hardware_service=None):
    app = MagicMock()
    app.state.hardware_service = hardware_service
    return app


def test_hardware_health_not_configured():
    app = _make_app(hardware_service=None)
    result = _check_hardware_detection(app)
    assert result.name == "hardware-detection"
    assert result.status == "not-configured"


def test_hardware_health_no_snapshot_yet():
    from sovereign_backend.hardware.cache import HardwareCache
    from sovereign_backend.hardware.service import HardwareService
    cache = HardwareCache()
    svc = HardwareService(cache=cache)
    app = _make_app(hardware_service=svc)
    result = _check_hardware_detection(app)
    assert result.status == "healthy"


def test_hardware_health_healthy_with_snapshot():
    from sovereign_backend.hardware.cache import HardwareCache
    from sovereign_backend.hardware.service import HardwareService
    from sovereign_backend.hardware.models import (
        CpuCapability, MemoryCapability, StorageCapability,
        RuntimeHints, HardwareSnapshot,
    )
    cache = HardwareCache(ttl_seconds=60)
    snap = HardwareSnapshot(
        snapshot_revision=1,
        detected_at="2024-01-01T00:00:00+00:00",
        platform="test",
        cpu=CpuCapability(),
        memory=MemoryCapability(),
        storage=StorageCapability(),
        runtime_hints=RuntimeHints(),
    )
    cache.set(snap)
    svc = HardwareService(cache=cache)
    app = _make_app(hardware_service=svc)
    result = _check_hardware_detection(app)
    assert result.status == "healthy"


def test_hardware_health_degraded_when_stale():
    from sovereign_backend.hardware.cache import HardwareCache
    from sovereign_backend.hardware.service import HardwareService
    from sovereign_backend.hardware.models import (
        CpuCapability, MemoryCapability, StorageCapability,
        RuntimeHints, HardwareSnapshot,
    )
    import time
    cache = HardwareCache(ttl_seconds=0.05)
    snap = HardwareSnapshot(
        snapshot_revision=1,
        detected_at="2024-01-01T00:00:00+00:00",
        platform="test",
        cpu=CpuCapability(),
        memory=MemoryCapability(),
        storage=StorageCapability(),
        runtime_hints=RuntimeHints(),
    )
    cache.set(snap)
    time.sleep(0.1)  # Let it expire
    svc = HardwareService(cache=cache)
    app = _make_app(hardware_service=svc)
    result = _check_hardware_detection(app)
    assert result.status == "degraded"
