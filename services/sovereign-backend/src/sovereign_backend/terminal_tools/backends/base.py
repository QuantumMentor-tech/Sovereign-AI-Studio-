"""
Abstract sandbox backend interface for Step 53.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from sovereign_backend.terminal_tools.models import SandboxBackendRecord
from sovereign_backend.terminal_tools.resource_limits import ResourceLimits


@dataclass
class SandboxRunResult:
    exit_code: int
    stdout_bytes: bytes
    stderr_bytes: bytes
    timed_out: bool = False
    cancelled: bool = False
    interactive_blocked: bool = False
    failure_code: str | None = None
    duration_ms: int = 0


class SandboxBackend(Protocol):
    def probe(self) -> SandboxBackendRecord: ...

    async def execute(
        self,
        *,
        executable_path: Path,
        argv: list[str],
        working_dir: Path,
        env: dict[str, str],
        limits: ResourceLimits,
        sandbox_mode: str,
    ) -> SandboxRunResult: ...
