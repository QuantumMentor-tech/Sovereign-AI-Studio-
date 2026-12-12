"""
Workspace root validation for Step 52.
Rejects filesystem/drive roots, home directory itself, Sovereign private data
directory, symlinks, junctions, and overlapping roots.
"""
from __future__ import annotations

import os
from pathlib import Path

from sovereign_backend.workspace_tools.symlink_policy import assert_not_symlink_or_reparse


class WorkspaceRootValidationError(ValueError):
    """Raised when a selected workspace root fails security or policy validation."""


def validate_candidate_root_path(
    raw_path: str,
    *,
    sovereign_data_dir: Path | None = None,
    existing_root_paths: list[str] | None = None,
) -> Path:
    if not raw_path or not isinstance(raw_path, str):
        raise WorkspaceRootValidationError("Workspace root path is required.")
    if raw_path.startswith("\\\\"):
        raise WorkspaceRootValidationError("UNC network roots are prohibited.")

    candidate = Path(raw_path)
    if not candidate.exists() or not candidate.is_dir():
        raise WorkspaceRootValidationError("Workspace root must be an existing local directory.")

    assert_not_symlink_or_reparse(candidate)
    canonical = candidate.resolve(strict=True)
    assert_not_symlink_or_reparse(canonical)

    # Block filesystem / drive root (e.g. C:\ or /)
    if canonical.parent == canonical:
        raise WorkspaceRootValidationError("Filesystem or drive roots cannot be registered.")

    # Block user home directory itself
    try:
        home = Path.home().resolve()
        if canonical == home:
            raise WorkspaceRootValidationError("User home root directory cannot be registered directly.")
    except RuntimeError:
        pass

    # Block overlap with Sovereign private data directory
    if sovereign_data_dir is not None:
        data_canon = sovereign_data_dir.resolve()
        if canonical == data_canon or data_canon in canonical.parents or canonical in data_canon.parents:
            raise WorkspaceRootValidationError("Workspace root cannot overlap Sovereign private data directory.")

    # Block duplicate or overlapping registered roots
    for existing in existing_root_paths or []:
        ex_canon = Path(existing).resolve()
        if os.name == "nt":
            if str(canonical).lower() == str(ex_canon).lower():
                raise WorkspaceRootValidationError("Duplicate workspace root.")
        else:
            if canonical == ex_canon:
                raise WorkspaceRootValidationError("Duplicate workspace root.")
        if ex_canon in canonical.parents or canonical in ex_canon.parents:
            raise WorkspaceRootValidationError("Overlapping workspace roots are prohibited.")

    return canonical
