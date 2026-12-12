"""
Sandbox capability evaluation and deterministic backend selection for Step 53.
"""
from __future__ import annotations

from sovereign_backend.terminal_tools.models import SandboxBackendRecord


class SandboxUnavailableError(PermissionError):
    """Raised when no sandbox backend satisfies the command profile's required security level."""


def select_sandbox_backend(
    backends: list[SandboxBackendRecord],
    *,
    required_security_level: str,
) -> SandboxBackendRecord:
    """Deterministic precedence: verified-isolated first, then restricted-host-process (only when allowed)."""
    available = [b for b in backends if b.availability_state == "available"]
    isolated = [b for b in available if b.security_level == "verified-isolated"]
    if isolated:
        isolated.sort(key=lambda b: b.backend_id)
        return isolated[0]

    if required_security_level == "verified-isolated":
        raise SandboxUnavailableError(
            "No 'verified-isolated' sandbox backend is available; project code execution is blocked."
        )

    restricted = [b for b in available if b.security_level == "restricted-host-process"]
    if restricted:
        restricted.sort(key=lambda b: b.backend_id)
        return restricted[0]

    raise SandboxUnavailableError("No compatible sandbox backend is available.")
