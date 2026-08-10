"""NVIDIA adapter tests — Step 31. Fixture-based, no real GPU required."""
import pytest
from unittest.mock import patch
from sovereign_backend.hardware.probe_runner import ProbeResult


NVIDIA_CSV_FIXTURE = """\
RTX 3090, 24576, 525.85.12
RTX 2080 Ti, 11264, 470.161.03
"""

NVIDIA_CSV_SINGLE = "RTX 4090, 24576, 530.41.03\n"


def _make_ok(stdout: str) -> ProbeResult:
    return ProbeResult(stdout=stdout, returncode=0)


def test_nvidia_detects_two_gpus():
    from sovereign_backend.hardware.accelerators.nvidia import detect_nvidia_devices
    with patch("sovereign_backend.hardware.accelerators.nvidia.probe_available", return_value="/usr/bin/nvidia-smi"), \
         patch("sovereign_backend.hardware.accelerators.nvidia.run_probe", return_value=_make_ok(NVIDIA_CSV_FIXTURE)):
        devices, warnings = detect_nvidia_devices()
    assert len(devices) == 2
    assert devices[0].vendor == "NVIDIA"
    assert devices[0].compute_backend_hint == "cuda"
    assert devices[0].runtime_available is False
    assert devices[0].sovereign_runtime_support == "not-yet-supported"


def test_nvidia_memory_parsed():
    from sovereign_backend.hardware.accelerators.nvidia import detect_nvidia_devices
    with patch("sovereign_backend.hardware.accelerators.nvidia.probe_available", return_value="/usr/bin/nvidia-smi"), \
         patch("sovereign_backend.hardware.accelerators.nvidia.run_probe", return_value=_make_ok(NVIDIA_CSV_SINGLE)):
        devices, _ = detect_nvidia_devices()
    assert devices[0].memory_total_bytes == 24576 * 1024 * 1024


def test_nvidia_no_uuid_in_output():
    from sovereign_backend.hardware.accelerators.nvidia import detect_nvidia_devices
    # Even if nvidia-smi returns UUID (which our query doesn't request), it must not appear
    malicious = "RTX 3090, 24576, 525.85.12, GPU-XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX\n"
    with patch("sovereign_backend.hardware.accelerators.nvidia.probe_available", return_value="/usr/bin/nvidia-smi"), \
         patch("sovereign_backend.hardware.accelerators.nvidia.run_probe", return_value=_make_ok(malicious)):
        devices, _ = detect_nvidia_devices()
    for d in devices:
        assert d.device_id.startswith("gpu-")
        # device_id must be synthetic, not the UUID
        assert "GPU-" not in d.device_id


def test_nvidia_not_available_returns_empty():
    from sovereign_backend.hardware.accelerators.nvidia import detect_nvidia_devices
    with patch("sovereign_backend.hardware.accelerators.nvidia.probe_available", return_value=None):
        devices, warnings = detect_nvidia_devices()
    assert devices == []
    assert warnings == []


def test_nvidia_timeout_produces_warning():
    from sovereign_backend.hardware.accelerators.nvidia import detect_nvidia_devices
    timeout_result = ProbeResult(timed_out=True, error="probe_timeout")
    with patch("sovereign_backend.hardware.accelerators.nvidia.probe_available", return_value="/usr/bin/nvidia-smi"), \
         patch("sovereign_backend.hardware.accelerators.nvidia.run_probe", return_value=timeout_result):
        devices, warnings = detect_nvidia_devices()
    assert devices == []
    assert len(warnings) > 0


def test_nvidia_confidence_reported():
    from sovereign_backend.hardware.accelerators.nvidia import detect_nvidia_devices
    with patch("sovereign_backend.hardware.accelerators.nvidia.probe_available", return_value="/usr/bin/nvidia-smi"), \
         patch("sovereign_backend.hardware.accelerators.nvidia.run_probe", return_value=_make_ok(NVIDIA_CSV_SINGLE)):
        devices, _ = detect_nvidia_devices()
    assert devices[0].confidence == "reported"
