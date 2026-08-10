"""
NVIDIA GPU detection — Step 31.
Uses nvidia-smi with fixed query. No UUID. No serial.
"""
from __future__ import annotations
import logging
from typing import Optional

from sovereign_backend.hardware.models import DeviceCapability
from sovereign_backend.hardware.normalization import (
    normalize_vendor_name, synthesize_device_id, safe_int, scrub_string,
)
from sovereign_backend.hardware.probe_runner import probe_available, run_probe

__all__ = ["detect_nvidia_devices"]

logger = logging.getLogger(__name__)

_QUERY = "--query-gpu=name,memory.total,driver_version"
_FORMAT = "--format=csv,noheader,nounits"


def detect_nvidia_devices() -> tuple[list[DeviceCapability], list[str]]:
    """
    Detect NVIDIA GPUs via nvidia-smi.
    Returns (devices, warnings).
    No UUID. No serial. runtime_available=False until validated by future step.
    """
    exe = probe_available("nvidia-smi")
    if not exe:
        return [], []

    result = run_probe(exe, (_QUERY, _FORMAT))
    if result.timed_out:
        return [], ["nvidia-smi probe timed out"]
    if not result.ok:
        if result.error == "probe_not_found":
            return [], []
        return [], [f"nvidia-smi returned non-zero: {result.returncode}"]

    devices: list[DeviceCapability] = []
    warnings: list[str] = []

    for i, line in enumerate(result.stdout.strip().splitlines()):
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 2:
            warnings.append(f"nvidia-smi: unexpected output format at line {i}")
            continue

        name = scrub_string(parts[0])
        mem_mib_raw = parts[1] if len(parts) > 1 else ""
        # driver_version = parts[2] if len(parts) > 2 else "" — not exposed in snapshot

        mem_bytes: int | None = None
        mem_mib = safe_int(mem_mib_raw)
        if mem_mib is not None:
            mem_bytes = mem_mib * 1024 * 1024

        device = DeviceCapability(
            device_id=synthesize_device_id("gpu", i),
            device_kind="gpu",
            vendor="NVIDIA",
            name=name,
            memory_total_bytes=mem_bytes,
            compute_backend_hint="cuda",
            detection_status="detected",
            runtime_available=False,
            sovereign_runtime_support="not-yet-supported",
            confidence="reported",
            warnings=[],
        )
        devices.append(device)

    if devices:
        logger.info('{"event": "nvidia_detected", "count": %d}', len(devices))

    return devices, warnings
