"""
Local Git repository structure and state validation for Step 54.
Rejects bare repositories, gitfile indirection, linked worktrees, submodules,
and detects active conflicts or Git lock files.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from sovereign_backend.workspace_tools.symlink_policy import assert_not_symlink_or_reparse


@dataclass(frozen=True)
class RepoValidationOutcome:
    valid: bool
    state: str  # active | missing | invalid | unsupported | conflicted | locked
    reasons: list[str]


def validate_local_repository(repo_path: Path, *, workspace_root: Path) -> RepoValidationOutcome:
    reasons: list[str] = []
    if not repo_path.exists() or not repo_path.is_dir():
        return RepoValidationOutcome(False, "missing", ["Repository directory does not exist."])

    try:
        assert_not_symlink_or_reparse(repo_path)
        canon_repo = repo_path.resolve(strict=True)
        canon_ws = workspace_root.resolve(strict=True)
        canon_repo.relative_to(canon_ws)
    except Exception:
        return RepoValidationOutcome(False, "invalid", ["Repository escapes approved workspace root or is a symlink."])

    # Bare repository check
    if (canon_repo / "HEAD").is_file() and (canon_repo / "objects").is_dir() and not (canon_repo / ".git").exists():
        return RepoValidationOutcome(False, "unsupported", ["Bare repositories are unsupported in Step 54."])

    dot_git = canon_repo / ".git"
    if not dot_git.exists():
        return RepoValidationOutcome(False, "invalid", ["Missing .git directory."])

    if dot_git.is_file():
        return RepoValidationOutcome(
            False,
            "unsupported",
            ["Linked worktrees and submodule gitfile indirection are unsupported in Step 54."],
        )

    try:
        assert_not_symlink_or_reparse(dot_git)
    except Exception:
        return RepoValidationOutcome(False, "invalid", [".git cannot be a symlink or reparse point."])

    if (dot_git / "index.lock").exists():
        return RepoValidationOutcome(False, "locked", ["Git index.lock file exists."])

    for conflict_marker in ("MERGE_HEAD", "REBASE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "BISECT_LOG"):
        if (dot_git / conflict_marker).exists():
            return RepoValidationOutcome(
                False,
                "conflicted",
                [f"Unsupported active Git state detected ({conflict_marker})."],
            )

    return RepoValidationOutcome(True, "active", [])
