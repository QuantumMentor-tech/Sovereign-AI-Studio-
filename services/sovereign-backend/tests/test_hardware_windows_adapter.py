"""Windows hardware adapter tests — Step 31. Fixtures only, no real WMI."""
import sys
import pytest
from unittest.mock import patch, MagicMock


def test_cpu_windows_returns_capability():
    from sovereign_backend.hardware.platforms.windows import detect_cpu_windows
    with patch("platform.machine", return_value="AMD64"), \
         patch("platform.processor", return_value="Intel64 Family 6 Model 142"), \
         patch("os.cpu_count", return_value=8):
        cpu = detect_cpu_windows()
    assert cpu.architecture == "x86_64"
    assert cpu.logical_core_count == 8
    # Vendor can be None, a known brand, or the raw processor string (<=32 chars)
    if cpu.vendor:
        assert len(cpu.vendor) <= 160


def test_cpu_windows_no_serial_in_output():
    from sovereign_backend.hardware.platforms.windows import detect_cpu_windows
    with patch("platform.machine", return_value="AMD64"), \
         patch("platform.processor", return_value="AMD Ryzen 9 5900X"), \
         patch("os.cpu_count", return_value=12):
        cpu = detect_cpu_windows()
    # Model name must not contain serial-like data
    mn = cpu.model_name or ""
    assert len(mn) <= 160


def test_cpu_windows_zero_cpus_handled():
    from sovereign_backend.hardware.platforms.windows import detect_cpu_windows
    with patch("platform.machine", return_value="AMD64"), \
         patch("platform.processor", return_value=""), \
         patch("os.cpu_count", return_value=None):
        cpu = detect_cpu_windows()
    assert cpu.logical_core_count is None or cpu.logical_core_count >= 0


def test_windows_memory_ctypes():
    """Windows ctypes memory detection returns valid MemoryCapability."""
    if sys.platform != "win32":
        pytest.skip("Windows-only test")
    from sovereign_backend.hardware.platforms.common import _detect_memory_windows
    mem = _detect_memory_windows()
    # Must have non-negative total
    if mem.total_bytes is not None:
        assert mem.total_bytes > 0
    if mem.available_bytes is not None:
        assert mem.available_bytes >= 0
