"""
Safe subprocess probe runner — Step 31.
Allowlist-only executables. Fixed arguments. No shell. Bounded output. Timeout.
"""
from __future__ import annotations
import logging
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional

__all__ = ["run_probe", "probe_available", "ProbeResult"]

logger = logging.getLogger(__name__)

_DEFAULT_TIMEOUT = 2.0
_MAX_OUTPUT_BYTES = 256 * 1024  # 256 KiB

# Allowlist: executable name → approved fixed-argument signatures
_ALLOWLIST: dict[str, list[tuple[str, ...]]] = {
    "nvidia-smi": [
        ("--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"),
    ],
    "rocminfo": [
        (),
    ],
    "rocm-smi": [
        ("--showproductname",),
        ("--showmeminfo", "vram", "--json"),
    ],
    "/usr/sbin/sysctl": [
        ("-n", "hw.physicalcpu"),
        ("-n", "hw.logicalcpu"),
        ("-n", "hw.memsize"),
        ("-n", "machdep.cpu.brand_string"),
        ("-n", "machdep.cpu.features"),
        ("-n", "machdep.cpu.leaf7_features"),
        ("-n", "hw.optional.arm64"),
        ("-n", "hw.optional.avx2_0"),
        ("-n", "hw.optional.avx512f"),
        ("-a",),
    ],
    "/usr/sbin/system_profiler": [
        ("SPDisplaysDataType", "-json"),
    ],
}

# Map platform-independent names to full paths where needed
_PLATFORM_PATHS: dict[str, str] = {
    "sysctl": "/usr/sbin/sysctl",
    "system_profiler": "/usr/sbin/system_profiler",
}


class ProbeResult:
    def __init__(
        self,
        stdout: str = "",
        stderr: str = "",
        returncode: int = 0,
        timed_out: bool = False,
        error: str | None = None,
    ) -> None:
        self.stdout = stdout
        self.stderr = stderr
        self.returncode = returncode
        self.timed_out = timed_out
        self.error = error

    @property
    def ok(self) -> bool:
        return not self.timed_out and self.error is None and self.returncode == 0


def probe_available(name: str) -> Optional[str]:
    """Return full path if executable is on PATH and in allowlist. None otherwise."""
    # Handle platform paths
    full = _PLATFORM_PATHS.get(name, name)
    if full.startswith("/"):
        path = Path(full)
        if path.exists() and path.is_file():
            return full
        return None
    found = shutil.which(name)
    if found and name in _ALLOWLIST:
        return found
    return None


def _is_approved(executable: str, args: tuple[str, ...]) -> bool:
    """Check that this exact executable + argument combination is in the allowlist."""
    base = Path(executable).name
    # Try by base name first, then full path
    approved_sigs = _ALLOWLIST.get(executable) or _ALLOWLIST.get(base)
    if not approved_sigs:
        return False
    for sig in approved_sigs:
        if args == sig:
            return True
    return False


def run_probe(
    executable: str,
    args: tuple[str, ...] = (),
    timeout: float = _DEFAULT_TIMEOUT,
    env: dict[str, str] | None = None,
) -> ProbeResult:
    """
    Run an allowlisted subprocess probe.
    shell=False always. Fixed arguments only. Bounded output. Timeout enforced.
    """
    if not _is_approved(executable, args):
        logger.warning(
            '{"event": "probe_not_approved", "executable": "%s"}',
            Path(executable).name,
        )
        return ProbeResult(error="probe_not_approved")

    cmd = [executable, *args]

    # Sanitized minimal environment
    safe_env: dict[str, str] = {}
    if sys.platform == "win32":
        import os
        for k in ("SystemRoot", "SYSTEMROOT", "PATH", "PATHEXT", "WINDIR"):
            v = os.environ.get(k)
            if v:
                safe_env[k] = v
    else:
        import os
        for k in ("PATH", "LANG", "LC_ALL"):
            v = os.environ.get(k)
            if v:
                safe_env[k] = v

    if env:
        # Only allow explicit safe overrides
        for k, v in env.items():
            if k in safe_env:
                safe_env[k] = v

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            timeout=timeout,
            shell=False,
            stdin=subprocess.DEVNULL,
            env=safe_env,
        )
        stdout = proc.stdout[:_MAX_OUTPUT_BYTES].decode("utf-8", errors="replace")
        stderr = proc.stderr[:_MAX_OUTPUT_BYTES].decode("utf-8", errors="replace")
        return ProbeResult(
            stdout=stdout,
            stderr=stderr,
            returncode=proc.returncode,
        )
    except subprocess.TimeoutExpired:
        logger.warning('{"event": "probe_timeout", "executable": "%s"}', Path(executable).name)
        return ProbeResult(timed_out=True, error="probe_timeout")
    except FileNotFoundError:
        return ProbeResult(error="probe_not_found")
    except PermissionError:
        return ProbeResult(error="probe_permission_denied")
    except Exception as exc:
        logger.warning(
            '{"event": "probe_error", "executable": "%s", "error_type": "%s"}',
            Path(executable).name, type(exc).__name__,
        )
        return ProbeResult(error=f"probe_error_{type(exc).__name__}")
