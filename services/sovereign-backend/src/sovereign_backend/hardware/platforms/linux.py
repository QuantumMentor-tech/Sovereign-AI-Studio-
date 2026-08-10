"""
Linux hardware adapter — Step 31.
Reads /proc/cpuinfo and /proc/meminfo. Bounded reads. No PII.
"""
from __future__ import annotations
import re
from pathlib import Path
from typing import Optional

from sovereign_backend.hardware.models import CpuCapability, MemoryCapability
from sovereign_backend.hardware.normalization import (
    normalize_architecture, normalize_cpu_vendor, normalize_instruction_hints,
    safe_int, scrub_string,
)
from sovereign_backend.hardware.privacy import scrub_string as _scrub
from sovereign_backend.hardware.platforms.common import detect_cpu_common

__all__ = ["detect_cpu_linux", "detect_memory_linux", "list_drm_devices"]

_MAX_PROC_READ = 512 * 1024  # 512 KiB max for /proc files


def _read_proc(path: str, max_bytes: int = _MAX_PROC_READ) -> str:
    try:
        with open(path, "r", errors="replace") as f:
            return f.read(max_bytes)
    except Exception:
        return ""


def detect_cpu_linux() -> CpuCapability:
    """Parse /proc/cpuinfo for CPU details. No PII."""
    content = _read_proc("/proc/cpuinfo")
    if not content:
        return detect_cpu_common()

    import os, sys, platform
    from sovereign_backend.hardware.normalization import normalize_architecture

    # Parse key fields from first processor block
    vendor: str | None = None
    model_name: str | None = None
    flags: list[str] = []
    physical_ids: set[str] = set()
    logical_count = 0

    for line in content.splitlines():
        if ":" not in line:
            continue
        key, _, val = line.partition(":")
        key = key.strip().lower()
        val = val.strip()
        if key == "vendor_id":
            vendor = normalize_cpu_vendor(val)
        elif key == "model name":
            model_name = scrub_string(val)
        elif key == "flags" or key == "features":
            flags = val.split()
        elif key == "processor":
            logical_count += 1
        elif key == "physical id":
            physical_ids.add(val)

    arch = normalize_architecture(platform.machine())
    inst_hints = normalize_instruction_hints(flags)
    physical = len(physical_ids) if physical_ids else None

    # Use stdlib for logical count as ground truth
    stdlib_logical = os.cpu_count()
    final_logical = stdlib_logical or (logical_count if logical_count > 0 else None)

    return CpuCapability(
        architecture=arch,
        logical_core_count=final_logical,
        physical_core_count=physical,
        vendor=vendor,
        model_name=model_name,
        instruction_set_hints=inst_hints,
        confidence="reported",
    )


def detect_memory_linux() -> MemoryCapability:
    """Parse /proc/meminfo for memory values."""
    content = _read_proc("/proc/meminfo")
    if not content:
        from sovereign_backend.hardware.platforms.common import detect_memory_common
        return detect_memory_common()

    values: dict[str, int] = {}
    for line in content.splitlines():
        if ":" not in line:
            continue
        key, _, val = line.partition(":")
        key = key.strip()
        val = val.strip()
        # Values are in kB
        m = re.match(r'^(\d+)\s*kB?$', val, re.IGNORECASE)
        if m:
            values[key] = int(m.group(1)) * 1024

    total = values.get("MemTotal")
    avail = values.get("MemAvailable") or values.get("MemFree")
    if avail and total and avail > total:
        avail = total

    return MemoryCapability(
        total_bytes=total,
        available_bytes=avail,
        availability_confidence="verified" if total else "unknown",
    )


def list_drm_devices() -> list[str]:
    """
    List DRM device names from /sys/class/drm without reading serial numbers.
    Returns synthetic names only.
    """
    drm_path = Path("/sys/class/drm")
    if not drm_path.exists():
        return []
    try:
        entries = []
        for entry in sorted(drm_path.iterdir()):
            # Only include card entries, not renderD or other special files
            name = entry.name
            if re.match(r'^card\d+$', name):
                entries.append(name)
        return entries[:8]  # bounded
    except Exception:
        return []
