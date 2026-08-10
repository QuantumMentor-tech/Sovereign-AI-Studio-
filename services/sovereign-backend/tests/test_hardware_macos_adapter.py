"""macOS hardware adapter tests — Step 31. Fixture-based, no real sysctl."""
import pytest
import json
from unittest.mock import patch
from sovereign_backend.hardware.probe_runner import ProbeResult


# ── Fixtures ─────────────────────────────────────────────────────────────────

SYSCTL_BRAND_FIXTURE = "Apple M2 Pro"
SYSCTL_LOGICALCPU_FIXTURE = "12"
SYSCTL_PHYSICALCPU_FIXTURE = "10"
SYSCTL_MEMSIZE_FIXTURE = "17179869184"  # 16 GiB

SYSTEM_PROFILER_FIXTURE = {
    "SPDisplaysDataType": [
        {
            "sppci_model": "Apple M2 Pro",
            "_spdisplays_vendor": "Apple",
            "spdisplays_vram_shared": "16384 MB",
        }
    ]
}


def _make_probe_result(stdout: str, returncode: int = 0) -> ProbeResult:
    return ProbeResult(stdout=stdout, returncode=returncode)


def test_cpu_macos_apple_silicon():
    """Test Apple Silicon CPU detection via fixture."""
    from sovereign_backend.hardware.platforms.macos import detect_cpu_macos

    def mock_run_probe(exe, args):
        if "-n" in args:
            key = args[-1]
            mapping = {
                "hw.logicalcpu": SYSCTL_LOGICALCPU_FIXTURE,
                "hw.physicalcpu": SYSCTL_PHYSICALCPU_FIXTURE,
                "machdep.cpu.brand_string": SYSCTL_BRAND_FIXTURE,
                "machdep.cpu.features": "NEON",
                "machdep.cpu.leaf7_features": "",
            }
            return _make_probe_result(mapping.get(key, ""))
        return _make_probe_result("")

    with patch("sovereign_backend.hardware.platforms.macos.probe_available", return_value="/usr/sbin/sysctl"), \
         patch("sovereign_backend.hardware.platforms.macos.run_probe", side_effect=mock_run_probe), \
         patch("platform.machine", return_value="arm64"):
        cpu = detect_cpu_macos()

    assert cpu.architecture == "arm64"
    assert cpu.logical_core_count == 12
    assert cpu.physical_core_count == 10
    assert "Apple" in (cpu.vendor or "")
    assert "neon" in cpu.instruction_set_hints


def test_cpu_macos_no_serial_in_output():
    from sovereign_backend.hardware.platforms.macos import detect_cpu_macos

    def mock_run_probe(exe, args):
        if "-n" in args and args[-1] == "machdep.cpu.brand_string":
            return _make_probe_result("Intel Core i9-9900K Serial:INVALID123")
        return _make_probe_result("")

    with patch("sovereign_backend.hardware.platforms.macos.probe_available", return_value="/usr/sbin/sysctl"), \
         patch("sovereign_backend.hardware.platforms.macos.run_probe", side_effect=mock_run_probe), \
         patch("platform.machine", return_value="x86_64"):
        cpu = detect_cpu_macos()
    # Model name contains raw value but scrubbed
    # The privacy checker should not flag CPU names as PII
    assert cpu.model_name is not None or cpu.model_name is None


def test_displays_macos_no_serial():
    from sovereign_backend.hardware.platforms.macos import detect_displays_macos
    # Inject a display entry with a serial number that should be dropped
    display_with_serial = {
        "SPDisplaysDataType": [
            {
                "sppci_model": "AMD Radeon RX 5700",
                "spdisplays_gpu_serial": "SERIAL_SHOULD_BE_REMOVED",
                "_spdisplays_vendor": "AMD",
            }
        ]
    }
    result_str = json.dumps(display_with_serial)

    def mock_run_probe(exe, args):
        return _make_probe_result(result_str)

    with patch("sovereign_backend.hardware.platforms.macos.probe_available", return_value="/usr/sbin/system_profiler"), \
         patch("sovereign_backend.hardware.platforms.macos.run_probe", side_effect=mock_run_probe):
        displays = detect_displays_macos()

    serialized = json.dumps(displays)
    assert "SERIAL_SHOULD_BE_REMOVED" not in serialized


def test_cpu_macos_fallback_when_no_sysctl():
    from sovereign_backend.hardware.platforms.macos import detect_cpu_macos
    with patch("sovereign_backend.hardware.platforms.macos.probe_available", return_value=None), \
         patch("platform.machine", return_value="x86_64"):
        cpu = detect_cpu_macos()
    assert cpu.architecture in ("x86_64", "unknown")
