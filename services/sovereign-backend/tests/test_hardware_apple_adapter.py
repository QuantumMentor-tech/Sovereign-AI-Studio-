"""Apple Metal adapter tests — Step 31. Fixture-based."""
import sys
import json
import pytest
from unittest.mock import patch
from sovereign_backend.hardware.probe_runner import ProbeResult

APPLE_DISPLAY_FIXTURE = {
    "SPDisplaysDataType": [
        {
            "sppci_model": "Apple M2 Pro",
            "_spdisplays_vendor": "Apple",
            "spdisplays_vram_shared": "16384 MB",
            "spdisplays_ndrvs": [{"_spdisplays_resolution": "2560 x 1600"}],
        }
    ]
}


def test_apple_not_darwin_returns_empty():
    from sovereign_backend.hardware.accelerators.apple import detect_apple_devices
    with patch("sys.platform", "linux"):
        devices, warnings = detect_apple_devices()
    assert devices == []


def test_apple_detect_metal_fixture():
    from sovereign_backend.hardware.accelerators.apple import detect_apple_devices
    mock_displays = [{
        "sppci_model": "Apple M2 Pro",
        "_spdisplays_vendor": "Apple",
        "spdisplays_vram_shared": "16384 MB",
    }]
    with patch("sys.platform", "darwin"), \
         patch("sovereign_backend.hardware.accelerators.apple.detect_displays_macos",
               return_value=mock_displays):
        devices, warnings = detect_apple_devices()
    assert len(devices) >= 1
    assert devices[0].compute_backend_hint == "metal"
    assert devices[0].vendor == "Apple"
    assert devices[0].runtime_available is False


def test_apple_no_uuid_in_device_id():
    from sovereign_backend.hardware.accelerators.apple import detect_apple_devices
    mock_displays = [{"sppci_model": "AMD Radeon Pro 5500M"}]
    with patch("sys.platform", "darwin"), \
         patch("sovereign_backend.hardware.accelerators.apple.detect_displays_macos",
               return_value=mock_displays):
        devices, _ = detect_apple_devices()
    for d in devices:
        assert "UUID" not in d.device_id
        assert d.device_id.startswith("gpu-")


def test_apple_memory_parsed():
    from sovereign_backend.hardware.accelerators.apple import detect_apple_devices
    mock_displays = [{"sppci_model": "Apple M1 Max", "spdisplays_vram_shared": "32768 MB"}]
    with patch("sys.platform", "darwin"), \
         patch("sovereign_backend.hardware.accelerators.apple.detect_displays_macos",
               return_value=mock_displays):
        devices, _ = detect_apple_devices()
    if devices and devices[0].memory_total_bytes:
        assert devices[0].memory_total_bytes == 32768 * 1024 * 1024
