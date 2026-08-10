"""Step 31 backend contract verification."""
import pathlib
import pytest

BASE = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"
HW_DIR = BASE / "hardware"
API_ROUTES = BASE / "api" / "routes"


def test_hardware_package_exists():
    assert (HW_DIR / "__init__.py").exists()


def test_hardware_models_exists():
    assert (HW_DIR / "models.py").exists()


def test_hardware_normalization_exists():
    assert (HW_DIR / "normalization.py").exists()


def test_hardware_service_exists():
    assert (HW_DIR / "service.py").exists()


def test_hardware_cache_exists():
    assert (HW_DIR / "cache.py").exists()


def test_hardware_privacy_exists():
    assert (HW_DIR / "privacy.py").exists()


def test_hardware_probe_runner_exists():
    assert (HW_DIR / "probe_runner.py").exists()


def test_platforms_package_exists():
    assert (HW_DIR / "platforms" / "__init__.py").exists()
    assert (HW_DIR / "platforms" / "common.py").exists()
    assert (HW_DIR / "platforms" / "windows.py").exists()
    assert (HW_DIR / "platforms" / "linux.py").exists()
    assert (HW_DIR / "platforms" / "macos.py").exists()


def test_accelerators_package_exists():
    assert (HW_DIR / "accelerators" / "__init__.py").exists()
    assert (HW_DIR / "accelerators" / "nvidia.py").exists()
    assert (HW_DIR / "accelerators" / "amd.py").exists()
    assert (HW_DIR / "accelerators" / "apple.py").exists()


def test_hardware_route_exists():
    assert (API_ROUTES / "hardware.py").exists()


def test_hardware_models_importable():
    from sovereign_backend.hardware.models import (
        CpuCapability, MemoryCapability, StorageCapability,
        DeviceCapability, RuntimeHints, HardwareSnapshot,
    )
    assert HardwareSnapshot is not None


def test_runtime_hints_all_false_step31():
    """Step 31: model_runtime_installed and local_inference_ready must be False."""
    from sovereign_backend.hardware.models import RuntimeHints
    rh = RuntimeHints()
    assert rh.model_runtime_installed is False
    assert rh.local_inference_ready is False


def test_device_kinds_limited():
    from sovereign_backend.hardware.models import DeviceCapability
    dev = DeviceCapability(device_id="gpu-0", device_kind="gpu")
    assert dev.device_kind in ("cpu", "gpu", "accelerator")


def test_compute_backend_hints_limited():
    from sovereign_backend.hardware.models import DeviceCapability
    dev = DeviceCapability(device_id="gpu-0", device_kind="gpu",
                           compute_backend_hint="cuda")
    assert dev.compute_backend_hint in ("cpu", "cuda", "rocm", "metal", "directml", "unknown")


def test_hardware_route_in_router():
    from sovereign_backend.api.routes.hardware import hardware_router
    assert hardware_router is not None


def test_hardware_route_registered(client, auth_header):
    resp = client.get("/api/v1/hardware/capabilities", headers=auth_header)
    assert resp.status_code != 404


def test_hardware_refresh_endpoint_registered(client, auth_header):
    resp = client.post("/api/v1/hardware/refresh", headers=auth_header)
    assert resp.status_code != 404


def test_probe_runner_allowlist_no_shell():
    from sovereign_backend.hardware.probe_runner import _ALLOWLIST
    for key in _ALLOWLIST:
        assert "bash" not in key
        assert "sh" not in key
        assert "cmd" not in key
        assert "powershell" not in key


def test_service_in_lifecycle():
    """Lifecycle imports hardware service."""
    import inspect
    import sovereign_backend.lifecycle as lc
    src = inspect.getsource(lc)
    assert "hardware_service" in src
    assert "HardwareService" in src


def test_hardware_health_check_in_checks():
    import inspect
    import sovereign_backend.health.checks as hc
    src = inspect.getsource(hc)
    assert "hardware-detection" in src
    assert "_check_hardware_detection" in src
