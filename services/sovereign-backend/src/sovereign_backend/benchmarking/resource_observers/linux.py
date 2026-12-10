"""
Linux resource observer reading /proc/<owned-pid>/status or /proc/<owned-pid>/statm — Step 37.
Never enumerates /proc, bounds reads, and never exposes PIDs.
"""
from __future__ import annotations
import os
from pathlib import Path
from typing import Optional

from sovereign_backend.benchmarking.resource_observers.base import (
    BaseResourceObserver,
    ProcessMemorySample,
)

__all__ = [
    "LinuxResourceObserver",
    "parse_proc_status_rss_bytes",
    "parse_proc_statm_rss_bytes",
]

_MAX_PROC_READ_BYTES = 16_384


def parse_proc_status_rss_bytes(status_text: str) -> Optional[int]:
    """Parse VmRSS (or RssAnon fallback) from /proc/<pid>/status text."""
    for line in status_text.splitlines():
        if line.startswith("VmRSS:"):
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                return int(parts[1]) * 1024
    return None


def parse_proc_statm_rss_bytes(statm_text: str, page_size: int = 4096) -> Optional[int]:
    """Parse resident pages (second field) from /proc/<pid>/statm text."""
    parts = statm_text.strip().split()
    if len(parts) >= 2 and parts[1].isdigit():
        return int(parts[1]) * page_size
    return None


class LinuxResourceObserver(BaseResourceObserver):
    observer_name = "linux"

    def sample_process_memory(self, owned_pid: Optional[int] = None) -> ProcessMemorySample:
        target = str(int(owned_pid)) if (owned_pid is not None and owned_pid > 0) else "self"
        status_path = Path(f"/proc/{target}/status")
        try:
            with status_path.open("r", encoding="utf-8", errors="replace") as fh:
                content = fh.read(_MAX_PROC_READ_BYTES)
            rss = parse_proc_status_rss_bytes(content)
            if rss is not None:
                return ProcessMemorySample(rss_bytes=rss, confidence="measured")
        except OSError:
            pass

        statm_path = Path(f"/proc/{target}/statm")
        try:
            with statm_path.open("r", encoding="utf-8", errors="replace") as fh:
                content = fh.read(_MAX_PROC_READ_BYTES)
            page_size = os.sysconf("SC_PAGESIZE") if hasattr(os, "sysconf") else 4096
            rss = parse_proc_statm_rss_bytes(content, page_size=page_size)
            if rss is not None:
                return ProcessMemorySample(rss_bytes=rss, confidence="measured")
        except OSError:
            pass

        return ProcessMemorySample(
            rss_bytes=None,
            confidence="unavailable",
            warning="linux-proc-unavailable",
        )
