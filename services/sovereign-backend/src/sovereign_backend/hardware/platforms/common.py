"""
Common hardware detection using stdlib — Step 31.
Works on all platforms. No subprocesses. No PII.
"""
from __future__ import annotations
import os
import platform
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.hardware.models import (
    CpuCapability, MemoryCapability, StorageCapability,
)
from sovereign_backend.hardware.normalization import (
    normalize_architecture, safe_int, safe_float,
)

__all__ = [
    "detect_platform", "detect_cpu_common", "detect_memory_common",
    "detect_storage", "now_iso",
]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def detect_platform() -> tuple[str, Optional[str]]:
    """Return (platform_name, platform_version). No hostname. No username."""
    sys_plat = sys.platform
    if sys_plat.startswith("win"):
        return "windows", platform.version()[:32] if platform.version() else None
    elif sys_plat == "darwin":
        return "darwin", platform.mac_ver()[0] or None
    elif sys_plat.startswith("linux"):
        return "linux", platform.release()[:32] if platform.release() else None
    return sys_plat[:16], None


def detect_cpu_common() -> CpuCapability:
    """
    Detect CPU info using stdlib only.
    No subprocesses. No serial numbers. No PII.
    """
    raw_arch = platform.machine() or sys.maxsize.__class__.__name__
    arch = normalize_architecture(raw_arch)

    logical = safe_int(os.cpu_count(), None)

    # Physical CPU count — only where reliably available
    physical: int | None = None
    try:
        import psutil  # type: ignore[import]
        physical = psutil.cpu_count(logical=False)
    except ImportError:
        pass

    return CpuCapability(
        architecture=arch,
        logical_core_count=logical,
        physical_core_count=physical,
        vendor=None,
        model_name=None,
        instruction_set_hints=[],
        confidence="reported" if logical else "unknown",
    )


def detect_memory_common() -> MemoryCapability:
    """
    Detect memory using stdlib where possible.
    Falls back gracefully when unavailable.
    """
    try:
        import psutil  # type: ignore[import]
        vm = psutil.virtual_memory()
        total = vm.total if vm.total > 0 else None
        available = vm.available if vm.available >= 0 else None
        if available and total and available > total:
            available = total
        return MemoryCapability(
            total_bytes=total,
            available_bytes=available,
            availability_confidence="reported",
        )
    except ImportError:
        pass

    # No psutil — try platform-specific fallbacks via ctypes on Windows
    if sys.platform == "win32":
        return _detect_memory_windows()

    return MemoryCapability(availability_confidence="unknown")


def _detect_memory_windows() -> MemoryCapability:
    """Windows memory detection via ctypes MEMORYSTATUSEX. No psutil needed."""
    try:
        import ctypes
        class _MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        stat = _MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(stat)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))  # type: ignore[attr-defined]
        total = stat.ullTotalPhys if stat.ullTotalPhys > 0 else None
        avail = stat.ullAvailPhys if stat.ullAvailPhys >= 0 else None
        if avail and total and avail > total:
            avail = total
        return MemoryCapability(
            total_bytes=total,
            available_bytes=avail,
            availability_confidence="verified",
        )
    except Exception:
        return MemoryCapability(availability_confidence="unknown")


def detect_storage(data_dir: Path | None) -> StorageCapability:
    """
    Detect free space for the trusted data volume.
    The path is used internally — never returned in the snapshot.
    """
    if data_dir is None:
        return StorageCapability(confidence="unknown")
    try:
        usage = shutil.disk_usage(str(data_dir))
        free = usage.free if usage.free >= 0 else None
        total = usage.total if usage.total > 0 else None
        pct: float | None = None
        if total and total > 0:
            pct = round((usage.used / total) * 100.0, 1)
        return StorageCapability(
            free_bytes=free,
            total_bytes=total,
            usage_percentage=pct,
            confidence="verified",
        )
    except Exception:
        return StorageCapability(confidence="unknown")
