"""
Sandbox backend registry for Step 53.
"""
from __future__ import annotations

from sovereign_backend.terminal_tools.backends.base import SandboxBackend
from sovereign_backend.terminal_tools.models import SandboxBackendRecord
from sovereign_backend.terminal_tools.repository import TerminalToolsRepository
from sovereign_backend.terminal_tools.sandbox_capabilities import select_sandbox_backend
from sovereign_backend.terminal_tools.sandbox_discovery import (
    build_default_sandbox_backends,
    probe_all_backends,
)


class SandboxBackendRegistry:
    def __init__(self, repo: TerminalToolsRepository) -> None:
        self.repo = repo
        self._backends: dict[str, SandboxBackend] = build_default_sandbox_backends()

    def register_backend(self, backend_id: str, backend: SandboxBackend) -> None:
        self._backends[backend_id] = backend

    def probe_and_persist(self) -> list[SandboxBackendRecord]:
        records = probe_all_backends(self._backends)
        for rec in records:
            self.repo.upsert_sandbox_backend(rec)
        return records

    def list_backends(self) -> list[SandboxBackendRecord]:
        rows = self.repo.list_sandbox_backends()
        if not rows:
            return self.probe_and_persist()
        return rows

    def select_for_profile(self, required_security_level: str) -> tuple[SandboxBackendRecord, SandboxBackend]:
        records = self.list_backends()
        chosen = select_sandbox_backend(records, required_security_level=required_security_level)
        return chosen, self._backends[chosen.backend_id]
