"""AMD adapter tests — Step 31. Fixture-based."""
import pytest
from unittest.mock import patch
from sovereign_backend.hardware.probe_runner import ProbeResult

ROCMINFO_FIXTURE = """\
ROCk module is loaded
======================
HSA System Attributes
======================
Runtime Version:         1.1

======================
HSA Agents
======================
*******
Agent 1
*******
  Name:                    gfx1030
  Uuid:                    GPU-XXXXXXXXXXXXXXXX
  Marketing Name:          AMD Radeon RX 6900 XT
  Vendor Name:             AMD
  Device Type:             GPU
  Feature:                 KERNEL_DISPATCH
"""

ROCMINFO_NO_GPU = """\
*******
Agent 1
*******
  Name:                    cpu1
  Device Type:             CPU
"""


def _ok(stdout: str) -> ProbeResult:
    return ProbeResult(stdout=stdout, returncode=0)


def test_amd_detects_gpu():
    from sovereign_backend.hardware.accelerators.amd import detect_amd_devices
    with patch("sovereign_backend.hardware.accelerators.amd.probe_available", return_value="/opt/rocm/bin/rocminfo"), \
         patch("sovereign_backend.hardware.accelerators.amd.run_probe", return_value=_ok(ROCMINFO_FIXTURE)):
        devices, warnings = detect_amd_devices()
    assert len(devices) >= 1
    assert devices[0].vendor == "AMD"
    assert devices[0].compute_backend_hint == "rocm"
    assert devices[0].runtime_available is False


def test_amd_no_uuid_in_device_id():
    from sovereign_backend.hardware.accelerators.amd import detect_amd_devices
    with patch("sovereign_backend.hardware.accelerators.amd.probe_available", return_value="/opt/rocm/bin/rocminfo"), \
         patch("sovereign_backend.hardware.accelerators.amd.run_probe", return_value=_ok(ROCMINFO_FIXTURE)):
        devices, _ = detect_amd_devices()
    for d in devices:
        assert d.device_id.startswith("gpu-")
        assert "GPU-" not in d.device_id


def test_amd_not_available_empty():
    from sovereign_backend.hardware.accelerators.amd import detect_amd_devices
    with patch("sovereign_backend.hardware.accelerators.amd.probe_available", return_value=None):
        devices, warnings = detect_amd_devices()
    assert devices == []


def test_amd_timeout_warning():
    from sovereign_backend.hardware.accelerators.amd import detect_amd_devices
    timeout_result = ProbeResult(timed_out=True, error="probe_timeout")
    with patch("sovereign_backend.hardware.accelerators.amd.probe_available", return_value="/opt/rocm/bin/rocminfo"), \
         patch("sovereign_backend.hardware.accelerators.amd.run_probe", return_value=timeout_result):
        devices, warnings = detect_amd_devices()
    assert devices == []
    assert len(warnings) > 0


def test_amd_no_gpu_device_type_empty():
    from sovereign_backend.hardware.accelerators.amd import detect_amd_devices
    # Patch probe_available to return rocminfo, rocm-smi to None
    def mock_available(name):
        if name == "rocminfo":
            return "/opt/rocm/bin/rocminfo"
        return None  # rocm-smi not available

    with patch("sovereign_backend.hardware.accelerators.amd.probe_available", side_effect=mock_available), \
         patch("sovereign_backend.hardware.accelerators.amd.run_probe", return_value=_ok(ROCMINFO_NO_GPU)):
        devices, _ = detect_amd_devices()
    assert devices == []
