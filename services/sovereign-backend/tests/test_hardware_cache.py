"""Hardware cache tests — Step 31."""
import time
import pytest
from sovereign_backend.hardware.cache import HardwareCache
from sovereign_backend.hardware.models import (
    CpuCapability, MemoryCapability, StorageCapability,
    RuntimeHints, HardwareSnapshot,
)


def _make_snapshot(revision: int = 1) -> HardwareSnapshot:
    return HardwareSnapshot(
        snapshot_revision=revision,
        detected_at="2024-01-01T00:00:00+00:00",
        platform="test",
        cpu=CpuCapability(architecture="x86_64"),
        memory=MemoryCapability(),
        storage=StorageCapability(),
        runtime_hints=RuntimeHints(),
    )


def test_cache_empty_initially():
    cache = HardwareCache(ttl_seconds=60)
    assert cache.get() is None


def test_cache_set_and_get():
    cache = HardwareCache(ttl_seconds=60)
    snap = _make_snapshot(1)
    cache.set(snap)
    result = cache.get()
    assert result is not None
    assert result.snapshot_revision == 1


def test_cache_expires():
    cache = HardwareCache(ttl_seconds=0.05)
    snap = _make_snapshot(1)
    cache.set(snap)
    time.sleep(0.1)
    assert cache.get() is None


def test_cache_get_or_stale_returns_stale():
    cache = HardwareCache(ttl_seconds=0.05)
    snap = _make_snapshot(1)
    cache.set(snap)
    time.sleep(0.1)
    result, is_stale = cache.get_or_stale()
    assert result is not None
    assert is_stale is True


def test_cache_invalidate():
    cache = HardwareCache(ttl_seconds=60)
    snap = _make_snapshot(1)
    cache.set(snap)
    cache.invalidate()
    assert cache.get() is None


def test_cache_clear():
    cache = HardwareCache(ttl_seconds=60)
    snap = _make_snapshot(1)
    cache.set(snap)
    cache.clear()
    assert cache.get() is None


def test_cache_age():
    cache = HardwareCache(ttl_seconds=60)
    assert cache.age_seconds == float("inf")
    snap = _make_snapshot(1)
    cache.set(snap)
    time.sleep(0.01)
    assert cache.age_seconds > 0
    assert cache.age_seconds < 1


def test_failed_refresh_preserves_stale():
    """Stale snapshot must still be accessible after TTL."""
    cache = HardwareCache(ttl_seconds=0.05)
    snap = _make_snapshot(1)
    cache.set(snap)
    time.sleep(0.1)
    result, stale = cache.get_or_stale()
    assert result is not None
    assert stale is True
    assert result.snapshot_revision == 1
