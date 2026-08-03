"""
ForgeMind Studio — tests/test_device.py

Tests for device detection helpers.
Must pass on CPU-only machines. Never requires CUDA or MPS.
"""

from __future__ import annotations

import pytest

from src.device import get_default_device_name, get_device_summary


def test_get_default_device_name_is_supported():
    """get_default_device_name() must return one of the supported strings."""
    result = get_default_device_name()
    assert result in ("cuda", "mps", "cpu"), (
        f"Unexpected device name: {result!r}"
    )


def test_get_default_device_name_cpu_fallback_always_works():
    """Even if CUDA/MPS are not available, 'cpu' is always valid."""
    result = get_default_device_name()
    # On any machine, this must be a non-empty string
    assert isinstance(result, str)
    assert len(result) > 0


def test_get_device_summary_returns_dict():
    """get_device_summary() returns a dict with at least one key."""
    result = get_device_summary()
    assert isinstance(result, dict)
    assert len(result) > 0


def test_is_torch_available_implied_by_device():
    """If torch is importable, device detection should not crash."""
    try:
        import torch  # noqa: F401
        result = get_default_device_name()
        assert result in ("cuda", "mps", "cpu")
    except ImportError:
        pytest.skip("torch not installed")
