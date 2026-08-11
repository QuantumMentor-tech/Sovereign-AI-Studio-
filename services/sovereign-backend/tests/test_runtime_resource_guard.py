"""Resource guard tests — Step 33."""
import pytest
from sovereign_backend.runtime.resource_guard import ResourceGuard, check_resource_advisory


def test_no_model_size_returns_unknown():
    guard = ResourceGuard(total_memory_bytes=16 * 1024**3, available_memory_bytes=8 * 1024**3)
    warnings = []
    state = guard.check(None, warnings)
    assert state == "unknown"
    assert len(warnings) > 0


def test_no_available_memory_returns_warning():
    guard = ResourceGuard(total_memory_bytes=None, available_memory_bytes=None)
    warnings = []
    state = guard.check(4 * 1024**3, warnings)
    assert state == "warning"


def test_small_model_fits():
    guard = ResourceGuard(total_memory_bytes=16 * 1024**3, available_memory_bytes=8 * 1024**3)
    warnings = []
    state = guard.check(1 * 1024**3, warnings)  # 1 GiB model, 8 GiB available
    assert state == "safe"


def test_large_model_blocked():
    guard = ResourceGuard(total_memory_bytes=8 * 1024**3, available_memory_bytes=4 * 1024**3)
    warnings = []
    state = guard.check(5 * 1024**3, warnings)  # 5 GiB model, 4 GiB available → blocked
    assert state in ("blocked", "warning")
    assert len(warnings) > 0


def test_cpu_not_blocked_for_no_gpu():
    """CPU use must not be blocked solely because there is no GPU."""
    guard = ResourceGuard(total_memory_bytes=16 * 1024**3, available_memory_bytes=14 * 1024**3)
    warnings = []
    state = guard.check(2 * 1024**3, warnings)
    assert state == "safe"
    assert not any("GPU" in w or "gpu" in w for w in warnings)


def test_check_resource_advisory_helper():
    warnings = []
    state = check_resource_advisory(
        model_size_bytes=1 * 1024**3,
        total_memory_bytes=16 * 1024**3,
        available_memory_bytes=8 * 1024**3,
        warnings=warnings,
    )
    assert state in ("safe", "warning")
