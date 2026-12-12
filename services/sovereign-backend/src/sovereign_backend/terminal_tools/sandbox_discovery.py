"""
Sandbox backend discovery for Step 53.
"""
from __future__ import annotations

from sovereign_backend.terminal_tools.backends.base import SandboxBackend
from sovereign_backend.terminal_tools.backends.container import ContainerSandboxBackend
from sovereign_backend.terminal_tools.backends.linux_bubblewrap import LinuxBubblewrapBackend
from sovereign_backend.terminal_tools.backends.macos_restricted import MacosRestrictedProcessBackend
from sovereign_backend.terminal_tools.backends.windows_restricted import WindowsRestrictedProcessBackend
from sovereign_backend.terminal_tools.models import SandboxBackendRecord


def build_default_sandbox_backends() -> dict[str, SandboxBackend]:
    backends: list[SandboxBackend] = [
        ContainerSandboxBackend("docker"),
        ContainerSandboxBackend("podman"),
        LinuxBubblewrapBackend(),
        WindowsRestrictedProcessBackend(),
        MacosRestrictedProcessBackend(),
    ]
    out: dict[str, SandboxBackend] = {}
    for b in backends:
        rec = b.probe()
        out[rec.backend_id] = b
    return out


def probe_all_backends(backends: dict[str, SandboxBackend]) -> list[SandboxBackendRecord]:
    return [b.probe() for b in backends.values()]
