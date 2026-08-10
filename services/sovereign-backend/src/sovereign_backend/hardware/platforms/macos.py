"""
macOS hardware adapter — Step 31.
Uses /usr/sbin/sysctl and /usr/sbin/system_profiler with fixed args.
No serial numbers. No device UUIDs. No hostnames. No usernames.
"""
from __future__ import annotations
import json
import platform
import re
from typing import Optional

from sovereign_backend.hardware.models import CpuCapability, MemoryCapability
from sovereign_backend.hardware.normalization import (
    normalize_architecture, normalize_cpu_vendor, normalize_instruction_hints,
    safe_int, scrub_string,
)
from sovereign_backend.hardware.probe_runner import run_probe, probe_available
from sovereign_backend.hardware.platforms.common import detect_cpu_common, detect_memory_common

__all__ = [
    "detect_cpu_macos", "detect_memory_macos",
    "detect_displays_macos",
]

_SYSCTL = "/usr/sbin/sysctl"
_SYS_PROF = "/usr/sbin/system_profiler"


def _sysctl_n(key: str) -> str:
    result = run_probe(_SYSCTL, ("-n", key))
    if result.ok:
        return result.stdout.strip()
    return ""


def detect_cpu_macos() -> CpuCapability:
    """Detect macOS CPU via sysctl. No serial. No hostname."""
    if not probe_available("sysctl"):
        return detect_cpu_common()

    arch = normalize_architecture(platform.machine())
    logical_raw = _sysctl_n("hw.logicalcpu")
    physical_raw = _sysctl_n("hw.physicalcpu")
    brand_raw = _sysctl_n("machdep.cpu.brand_string")

    logical = safe_int(logical_raw) if logical_raw else safe_int(
        str(__import__('os').cpu_count()), None
    )
    physical = safe_int(physical_raw) if physical_raw else None
    model_name = scrub_string(brand_raw) if brand_raw else None
    vendor = normalize_cpu_vendor(brand_raw or "")

    # Instruction set hints from sysctl flags
    flags_raw = _sysctl_n("machdep.cpu.features") + " " + _sysctl_n("machdep.cpu.leaf7_features")
    flags = flags_raw.split()

    # Check for Apple Silicon (ARM)
    is_arm64 = arch == "arm64"
    if is_arm64:
        flags.append("neon")

    inst_hints = normalize_instruction_hints(flags)

    return CpuCapability(
        architecture=arch,
        logical_core_count=logical,
        physical_core_count=physical,
        vendor=vendor,
        model_name=model_name,
        instruction_set_hints=inst_hints,
        confidence="reported",
    )


def detect_memory_macos() -> MemoryCapability:
    """Detect macOS memory via sysctl."""
    if not probe_available("sysctl"):
        return detect_memory_common()

    mem_raw = _sysctl_n("hw.memsize")
    total = safe_int(mem_raw) if mem_raw else None

    # Available memory: use common (psutil) path if available, else estimate
    from sovereign_backend.hardware.platforms.common import detect_memory_common as _common
    common = _common()
    avail = common.available_bytes

    return MemoryCapability(
        total_bytes=total,
        available_bytes=avail,
        availability_confidence="verified" if total else "unknown",
    )


def detect_displays_macos() -> list[dict]:
    """
    Use system_profiler to get display/GPU info.
    Discards serial numbers. Returns safe dicts only.
    """
    if not probe_available("system_profiler"):
        return []

    result = run_probe(_SYS_PROF, ("SPDisplaysDataType", "-json"))
    if not result.ok:
        return []

    try:
        data = json.loads(result.stdout)
    except Exception:
        return []

    displays = []
    for entry in data.get("SPDisplaysDataType", []):
        if not isinstance(entry, dict):
            continue
        safe = {}
        # Extract only safe fields — discard anything that looks like an ID or serial
        for key, val in entry.items():
            lower_k = key.lower()
            # Skip any field containing serial, uuid, id, address
            if any(bad in lower_k for bad in ("serial", "uuid", "_id", "address", "slot")):
                continue
            if isinstance(val, str):
                from sovereign_backend.hardware.privacy import scrub_string as _s
                cleaned = _s(val)
                if cleaned:
                    safe[key] = cleaned[:128]
            elif isinstance(val, (int, float, bool)):
                safe[key] = val
        if safe:
            displays.append(safe)

    return displays[:4]  # Bounded
