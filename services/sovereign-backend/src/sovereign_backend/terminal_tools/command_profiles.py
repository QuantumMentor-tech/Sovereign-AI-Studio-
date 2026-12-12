"""
Static versioned command profiles for Step 53.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CommandProfile:
    command_profile_id: str
    display_name: str
    safe_executable_name: str
    version: str
    required_security_level: str  # verified-isolated | restricted-host-process
    default_sandbox_mode: str  # read-only | ephemeral-write
    risk_level: str
    requires_high_risk_confirm: bool
    description: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "command_profile_id": self.command_profile_id,
            "display_name": self.display_name,
            "safe_executable_name": self.safe_executable_name,
            "version": self.version,
            "required_security_level": self.required_security_level,
            "default_sandbox_mode": self.default_sandbox_mode,
            "risk_level": self.risk_level,
            "requires_high_risk_confirm": self.requires_high_risk_confirm,
            "description": self.description,
        }


BUILTIN_COMMAND_PROFILES: dict[str, CommandProfile] = {
    "terminal.python-version": CommandProfile(
        command_profile_id="terminal.python-version",
        display_name="Python Version Probe",
        safe_executable_name="python",
        version="1.0.0",
        required_security_level="restricted-host-process",
        default_sandbox_mode="read-only",
        risk_level="low",
        requires_high_risk_confirm=False,
        description="Checks Python runtime version via direct argument array.",
    ),
    "terminal.node-version": CommandProfile(
        command_profile_id="terminal.node-version",
        display_name="Node.js Version Probe",
        safe_executable_name="node",
        version="1.0.0",
        required_security_level="restricted-host-process",
        default_sandbox_mode="read-only",
        risk_level="low",
        requires_high_risk_confirm=False,
        description="Checks Node.js runtime version via direct argument array.",
    ),
    "terminal.package-manager-version": CommandProfile(
        command_profile_id="terminal.package-manager-version",
        display_name="Package Manager Version Probe",
        safe_executable_name="pnpm",
        version="1.0.0",
        required_security_level="restricted-host-process",
        default_sandbox_mode="read-only",
        risk_level="low",
        requires_high_risk_confirm=False,
        description="Checks pnpm version via direct argument array.",
    ),
    "terminal.python-pytest": CommandProfile(
        command_profile_id="terminal.python-pytest",
        display_name="Python Pytest Runner",
        safe_executable_name="python",
        version="1.0.0",
        required_security_level="verified-isolated",
        default_sandbox_mode="ephemeral-write",
        risk_level="high",
        requires_high_risk_confirm=True,
        description="Runs bounded pytest suite inside an isolated ephemeral workspace snapshot.",
    ),
    "terminal.package-script": CommandProfile(
        command_profile_id="terminal.package-script",
        display_name="Package Manifest Script",
        safe_executable_name="pnpm",
        version="1.0.0",
        required_security_level="verified-isolated",
        default_sandbox_mode="ephemeral-write",
        risk_level="high",
        requires_high_risk_confirm=True,
        description="Runs an explicitly selected script from package.json inside verified isolation.",
    ),
}
