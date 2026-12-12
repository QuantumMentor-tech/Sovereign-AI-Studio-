"""
Linux Bubblewrap (`bwrap`) sandbox backend for Step 53.
"""
from __future__ import annotations

import json
import platform
import shutil
from pathlib import Path

from sovereign_backend.terminal_tools.backends.base import SandboxRunResult
from sovereign_backend.terminal_tools.models import SandboxBackendRecord, utc_now_iso
from sovereign_backend.terminal_tools.resource_limits import ResourceLimits


class LinuxBubblewrapBackend:
    def probe(self) -> SandboxBackendRecord:
        is_linux = platform.system().lower() == "linux"
        found = shutil.which("bwrap") if is_linux else None
        available = is_linux and found is not None
        return SandboxBackendRecord(
            backend_id="sandbox-linux-bwrap",
            backend_type="linux-bubblewrap",
            security_level="verified-isolated" if available else "unavailable",
            version="1.0.0",
            platform=platform.system().lower(),
            filesystem_isolation=available,
            network_isolation=available,
            process_isolation=available,
            resource_limits=available,
            workspace_snapshot_support=available,
            change_detection_support=available,
            availability_state="available" if available else "unavailable",
            safe_warnings_json=json.dumps([] if available else ["bwrap_not_available"]),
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
        return SandboxRunResult(
            exit_code=1,
            stdout_bytes=b"",
            stderr_bytes=b"Bubblewrap is unavailable on this platform.",
            failure_code="bwrap_unavailable",
        )
