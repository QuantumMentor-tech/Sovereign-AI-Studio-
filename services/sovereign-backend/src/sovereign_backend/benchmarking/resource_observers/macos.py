"""
macOS resource observer using resource.getrusage or fixed ps for one owned PID — Step 37.
No shell, fixed arguments, bounded output, no process enumeration, no PID exposure.
"""
from __future__ import annotations
import subprocess
from typing import Optional

from sovereign_backend.benchmarking.resource_observers.base import (
    BaseResourceObserver,
    ProcessMemorySample,
)

__all__ = ["MacOSResourceObserver", "parse_ps_rss_output"]


def parse_ps_rss_output(output: str) -> Optional[int]:
    """Parse `ps -o rss= -p <pid>` kilobytes output into bytes."""
    stripped = output.strip()
    if stripped.isdigit():
        return int(stripped) * 1024
    return None


class MacOSResourceObserver(BaseResourceObserver):
    observer_name = "macos"

    def sample_process_memory(self, owned_pid: Optional[int] = None) -> ProcessMemorySample:
        if owned_pid is not None and owned_pid > 0:
            try:
                proc = subprocess.run(
                    ["ps", "-o", "rss=", "-p", str(int(owned_pid))],
                    capture_output=True,
                    text=True,
                    timeout=2.0,
                    shell=False,
                    check=False,
                )
                if proc.returncode == 0:
                    rss = parse_ps_rss_output(proc.stdout[:128])
                    if rss is not None:
                        return ProcessMemorySample(rss_bytes=rss, confidence="measured")
            except Exception:
                return ProcessMemorySample(
                    rss_bytes=None,
                    confidence="unavailable",
                    warning="macos-ps-unavailable",
                )
            return ProcessMemorySample(
                rss_bytes=None,
                confidence="unavailable",
                warning="macos-owned-pid-unavailable",
            )

        try:
            import resource  # POSIX only
            usage = resource.getrusage(resource.RUSAGE_SELF)
            # On macOS ru_maxrss is in bytes
            if usage.ru_maxrss > 0:
                return ProcessMemorySample(rss_bytes=int(usage.ru_maxrss), confidence="measured")
        except Exception:
            pass
        return ProcessMemorySample(
            rss_bytes=None,
            confidence="unavailable",
            warning="macos-rusage-unavailable",
        )
