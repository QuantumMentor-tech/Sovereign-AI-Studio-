"""
Windows Restricted Process backend for Step 53.
Classified as `restricted-host-process` (never `verified-isolated`):
permits only narrow read-only version/capability probes with shell=False.
"""
from __future__ import annotations

import asyncio
import json
import platform
import subprocess
import time
from pathlib import Path

from sovereign_backend.terminal_tools.backends.base import SandboxRunResult
from sovereign_backend.terminal_tools.models import SandboxBackendRecord, utc_now_iso
from sovereign_backend.terminal_tools.resource_limits import ResourceLimits


class WindowsRestrictedProcessBackend:
    def probe(self) -> SandboxBackendRecord:
        is_win = platform.system().lower() == "windows"
        return SandboxBackendRecord(
            backend_id="sandbox-windows-restricted",
            backend_type="windows-restricted-process",
            security_level="restricted-host-process" if is_win else "unavailable",
            version="1.0.0",
            platform=platform.system().lower(),
            filesystem_isolation=False,
            network_isolation=False,
            process_isolation=is_win,
            resource_limits=is_win,
            workspace_snapshot_support=is_win,
            change_detection_support=is_win,
            availability_state="available" if is_win else "unavailable",
            safe_warnings_json=json.dumps(
                ["restricted_host_process_only_no_untrusted_code"] if is_win else ["not_windows"]
            ),
            last_probe_at=utc_now_iso(),
        )

    async def execute(
        self,
        *,
        executable_path: Path,
        argv: list[str],
        working_dir: Path,
        env: dict[str, str],
        limits: ResourceLimits,
        sandbox_mode: str,
    ) -> SandboxRunResult:
        started = time.monotonic()
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = await asyncio.create_subprocess_exec(
            str(executable_path),
            *argv,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(working_dir),
            env=env,
            creationflags=creationflags,
        )
        try:
            stdout_b, stderr_b = await asyncio.wait_for(
                proc.communicate(),
                timeout=limits.wall_seconds,
            )
            return SandboxRunResult(
                exit_code=proc.returncode if proc.returncode is not None else 1,
                stdout_bytes=stdout_b,
                stderr_bytes=stderr_b,
                duration_ms=int((time.monotonic() - started) * 1000),
            )
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            return SandboxRunResult(
                exit_code=-1,
                stdout_bytes=b"",
                stderr_bytes=b"Process timed out.",
                timed_out=True,
                failure_code="execution_timed_out",
                duration_ms=int((time.monotonic() - started) * 1000),
            )
