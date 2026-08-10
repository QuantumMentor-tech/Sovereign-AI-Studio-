"""
AMD GPU/ROCm detection — Step 31.
Uses rocminfo or rocm-smi when available. No unique device IDs. No serial.
"""
from __future__ import annotations
import logging
import re
from typing import Optional

from sovereign_backend.hardware.models import DeviceCapability
from sovereign_backend.hardware.normalization import (
    normalize_vendor_name, synthesize_device_id, scrub_string,
)
from sovereign_backend.hardware.probe_runner import probe_available, run_probe

__all__ = ["detect_amd_devices"]

logger = logging.getLogger(__name__)


def _parse_rocminfo(output: str) -> list[dict]:
    """Parse rocminfo output for GPU names. Discard IDs."""
    devices = []
    current: dict = {}
    for line in output.splitlines():
        line = line.strip()
        if line.startswith("*******") and current:
            devices.append(current)
            current = {}
        elif ":" in line:
            key, _, val = line.partition(":")
            key = key.strip().lower()
            val = val.strip()
            if key == "name" and val:
                current["name"] = scrub_string(val)
            elif key == "device type":
                current["device_type"] = val.lower()
    if current:
        devices.append(current)

    # Only return GPU-class devices
    return [d for d in devices if "gpu" in d.get("device_type", "")]


def detect_amd_devices() -> tuple[list[DeviceCapability], list[str]]:
    """
    Detect AMD GPUs. Returns (devices, warnings).
    runtime_available=False — ROCm runtime not verified in Step 31.
    """
    warnings: list[str] = []
    devices: list[DeviceCapability] = []

    # Try rocminfo first
    rocminfo = probe_available("rocminfo")
    if rocminfo:
        result = run_probe(rocminfo, ())
        if result.timed_out:
            warnings.append("rocminfo probe timed out")
        elif result.ok:
            parsed = _parse_rocminfo(result.stdout)
            for i, d in enumerate(parsed[:4]):
                name = d.get("name")
                devices.append(DeviceCapability(
                    device_id=synthesize_device_id("gpu", i),
                    device_kind="gpu",
                    vendor="AMD",
                    name=name,
                    memory_total_bytes=None,
                    compute_backend_hint="rocm",
                    detection_status="detected",
                    runtime_available=False,
                    sovereign_runtime_support="not-yet-supported",
                    confidence="reported",
                    warnings=[],
                ))
        else:
            warnings.append("rocminfo returned error")

    if not devices:
        # Try rocm-smi as fallback
        rocm_smi = probe_available("rocm-smi")
        if rocm_smi:
            result = run_probe(rocm_smi, ("--showproductname",))
            if result.timed_out:
                warnings.append("rocm-smi probe timed out")
            elif result.ok and result.stdout.strip():
                # Just note an AMD GPU was found
                devices.append(DeviceCapability(
                    device_id=synthesize_device_id("gpu", 0),
                    device_kind="gpu",
                    vendor="AMD",
                    name=scrub_string(result.stdout.splitlines()[0] if result.stdout else None),
                    memory_total_bytes=None,
                    compute_backend_hint="rocm",
                    detection_status="detected",
                    runtime_available=False,
                    sovereign_runtime_support="not-yet-supported",
                    confidence="inferred",
                    warnings=[],
                ))

    if devices:
        logger.info('{"event": "amd_detected", "count": %d}', len(devices))

    return devices, warnings
