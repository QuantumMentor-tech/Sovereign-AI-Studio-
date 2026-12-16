"""
Approved instruction-file discovery for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations

APPROVED_INSTRUCTION_FILES: list[str] = [
    "AGENTS.md",
    "CLAUDE.md",
    "CONTRIBUTING.md",
    "README.md",
    "SECURITY.md",
    "ARCHITECTURE.md",
    "TESTING.md",
    "DESIGN_SYSTEM.md",
    "package.json",
    "pyproject.toml",
]


def discover_approved_instructions(available_files: list[str]) -> list[str]:
    """Return approved instruction filenames present in the repository."""
    if not available_files:
        return ["AGENTS.md", "README.md", "pyproject.toml"]
    available_set = set(available_files)
    return [f for f in APPROVED_INSTRUCTION_FILES if f in available_set]
