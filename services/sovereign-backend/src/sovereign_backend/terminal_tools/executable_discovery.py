"""
Fixed system executable discovery for Step 53.
Rejects workspace-provided shadowing, relative paths, and user-provided paths.
Never exposes absolute executable paths to renderer.
"""
from __future__ import annotations

import shutil
from pathlib import Path

APPROVED_EXECUTABLES: frozenset[str] = frozenset({
    "python",
    "python3",
    "node",
    "npm",
    "pnpm",
    "yarn",
})


class ExecutableDiscoveryError(ValueError):
    """Raised when executable name is not approved or shadowed by workspace."""


def resolve_approved_executable(
    executable_name: str,
    *,
    workspace_root_path: Path | None = None,
) -> Path | None:
    if executable_name not in APPROVED_EXECUTABLES:
        raise ExecutableDiscoveryError(f"Executable '{executable_name}' is not in approved static list.")
    if any(sep in executable_name for sep in ("/", "\\", ":")):
        raise ExecutableDiscoveryError("Relative or explicit executable paths are prohibited.")

    found = shutil.which(executable_name)
    if not found:
        return None
    resolved = Path(found).resolve()
    if workspace_root_path is not None:
        ws_canon = workspace_root_path.resolve()
        if ws_canon in resolved.parents:
            raise ExecutableDiscoveryError(
                f"Workspace executable shadowing detected for '{executable_name}'."
            )
    return resolved
