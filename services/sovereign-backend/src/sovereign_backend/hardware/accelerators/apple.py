"""
Apple Metal detection — Step 31.
Reports Metal capability hint from macOS display data.
Does NOT load Metal frameworks or model runtimes.
"""
from __future__ import annotations
import sys
import logging
from typing import Optional

from sovereign_backend.hardware.models import DeviceCapability
from sovereign_backend.hardware.normalization import synthesize_device_id, scrub_string
from sovereign_backend.hardware.platforms.macos import detect_displays_macos

__all__ = ["detect_apple_devices"]

logger = logging.getLogger(__name__)


def detect_apple_devices() -> tuple[list[DeviceCapability], list[str]]:
    """
    Detect Apple GPU/Metal hint on macOS.
    Returns (devices, warnings).
    metal hint only — no Metal runtime loaded.
    """
    if sys.platform != "darwin":
        return [], []

    warnings: list[str] = []
    devices: list[DeviceCapability] = []

    try:
        displays = detect_displays_macos()
    except Exception as exc:
        warnings.append(f"macOS display probe failed: {type(exc).__name__}")
        return [], warnings

    for i, display in enumerate(displays[:4]):
        # Look for GPU name in various keys
        name_candidates = []
        for key in ("sppci_model", "_spdisplays_vendor", "spdisplays_vendor"):
            val = display.get(key)
            if val:
                name_candidates.append(str(val))

        name = scrub_string(name_candidates[0] if name_candidates else None)

        # Detect vendor
        vendor: str | None = None
        if name:
            lower = name.lower()
            if "apple" in lower or "m1" in lower or "m2" in lower or "m3" in lower:
                vendor = "Apple"
            elif "amd" in lower or "radeon" in lower:
                vendor = "AMD"
            elif "intel" in lower:
                vendor = "Intel"
            elif "nvidia" in lower:
                vendor = "NVIDIA"

        # Device memory (VRAM) — some Apple Silicon shares unified memory
        mem_raw = display.get("spdisplays_vram") or display.get("spdisplays_vram_shared")
        mem_bytes: int | None = None
        if mem_raw and isinstance(mem_raw, str):
            import re
            m = re.search(r'(\d+)\s*MB', str(mem_raw), re.IGNORECASE)
            if m:
                mem_bytes = int(m.group(1)) * 1024 * 1024
            m2 = re.search(r'(\d+)\s*GB', str(mem_raw), re.IGNORECASE)
            if m2:
                mem_bytes = int(m2.group(1)) * 1024 * 1024 * 1024

        device = DeviceCapability(
            device_id=synthesize_device_id("gpu", i),
            device_kind="gpu",
            vendor=vendor,
            name=name,
            memory_total_bytes=mem_bytes,
            compute_backend_hint="metal",
            detection_status="detected",
            runtime_available=False,
            sovereign_runtime_support="not-yet-supported",
            confidence="reported",
            warnings=[],
        )
        devices.append(device)

    if devices:
        logger.info('{"event": "apple_metal_detected", "count": %d}', len(devices))

    return devices, warnings
