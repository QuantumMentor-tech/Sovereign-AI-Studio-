"""
Windows resource observer using safe ctypes Win32 APIs — Step 37.
Monitors only the current process or one owned child PID.
Never enumerates all processes, never uses WMI, never uses PowerShell.
"""
from __future__ import annotations
import ctypes
import sys
from ctypes import wintypes
from typing import Optional

from sovereign_backend.benchmarking.resource_observers.base import (
    BaseResourceObserver,
    ProcessMemorySample,
)

__all__ = ["WindowsResourceObserver"]

_PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
_PROCESS_VM_READ = 0x0010


class _PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


class _MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD),
        ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_uint64),
        ("ullAvailPhys", ctypes.c_uint64),
        ("ullTotalPageFile", ctypes.c_uint64),
        ("ullAvailPageFile", ctypes.c_uint64),
        ("ullTotalVirtual", ctypes.c_uint64),
        ("ullAvailVirtual", ctypes.c_uint64),
        ("ullAvailExtendedVirtual", ctypes.c_uint64),
    ]


class WindowsResourceObserver(BaseResourceObserver):
    observer_name = "windows"

    def sample_process_memory(self, owned_pid: Optional[int] = None) -> ProcessMemorySample:
        if sys.platform != "win32":
            return ProcessMemorySample(
                rss_bytes=None,
                confidence="unavailable",
                warning="windows-observer-non-windows",
            )
        try:
            kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
            psapi = ctypes.windll.psapi  # type: ignore[attr-defined]
            counters = _PROCESS_MEMORY_COUNTERS()
            counters.cb = ctypes.sizeof(_PROCESS_MEMORY_COUNTERS)

            handle = None
            close_handle = False
            if owned_pid is not None and owned_pid > 0:
                handle = kernel32.OpenProcess(
                    _PROCESS_QUERY_LIMITED_INFORMATION | _PROCESS_VM_READ,
                    False,
                    int(owned_pid),
                )
                if not handle:
                    return ProcessMemorySample(
                        rss_bytes=None,
                        confidence="unavailable",
                        warning="owned-process-unreadable",
                    )
                close_handle = True
            else:
                handle = kernel32.GetCurrentProcess()

            try:
                ok = psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb)
                if not ok:
                    return ProcessMemorySample(
                        rss_bytes=None,
                        confidence="unavailable",
                        warning="memory-info-unavailable",
                    )
                return ProcessMemorySample(
                    rss_bytes=int(counters.WorkingSetSize),
                    confidence="measured",
                )
            finally:
                if close_handle and handle:
                    kernel32.CloseHandle(handle)
        except Exception:
            return ProcessMemorySample(
                rss_bytes=None,
                confidence="unavailable",
                warning="windows-memory-observer-failed",
            )

    def get_system_available_memory_bytes(self) -> Optional[int]:
        if sys.platform != "win32":
            return None
        try:
            kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined]
            status = _MEMORYSTATUSEX()
            status.dwLength = ctypes.sizeof(_MEMORYSTATUSEX)
            if kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                return int(status.ullAvailPhys)
        except Exception:
            return None
        return None
