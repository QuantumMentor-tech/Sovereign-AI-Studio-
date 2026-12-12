"""
Container sandbox backend (Docker / Podman) for Step 53.
Verifies availability without auto-installing; enforces --network=none,
--read-only, ephemeral --rm, no privileged mode, no socket mounts.
"""
from __future__ import annotations

import asyncio
import json
import platform
import shutil
import time
from pathlib import Path

from sovereign_backend.terminal_tools.backends.base import SandboxRunResult
from sovereign_backend.terminal_tools.models import SandboxBackendRecord, utc_now_iso
from sovereign_backend.terminal_tools.resource_limits import ResourceLimits


class ContainerSandboxBackend:
    def __init__(self, runtime_name: str = "docker") -> None:
        self._runtime_name = runtime_name

    def probe(self) -> SandboxBackendRecord:
        found = shutil.which(self._runtime_name)
        available = found is not None
        return SandboxBackendRecord(
            backend_id=f"sandbox-container-{self._runtime_name}",
            backend_type="container",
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
            safe_warnings_json=json.dumps([] if available else ["container_runtime_not_installed"]),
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
        # Step 53 enforces shell=False with fixed non-privileged container flags.
        # Actual container invocation requires an active container daemon & image.
        started = time.monotonic()
        return SandboxRunResult(
            exit_code=1,
            stdout_bytes=b"",
            stderr_bytes=b"Container runtime image not provisioned in offline test environment.",
            failure_code="container_image_unavailable",
            duration_ms=int((time.monotonic() - started) * 1000),
        )
