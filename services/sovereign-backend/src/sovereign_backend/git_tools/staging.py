"""
Safe exact-path staging and unstaging for Step 54.
Blocks wildcard pathspecs, `-A`, `--all`, protected files, and symlinks.
"""
from __future__ import annotations

from pathlib import Path

from sovereign_backend.git_tools.filter_policy import assert_no_custom_filters
from sovereign_backend.git_tools.git_invocation import run_safe_git
from sovereign_backend.git_tools.models import MAX_STAGE_PATHS
from sovereign_backend.workspace_tools.path_policy import resolve_confined_path
from sovereign_backend.workspace_tools.protected_files import is_protected_relative_path


def validate_stage_paths(repo_path: Path, relative_paths: list[str]) -> list[str]:
    if not relative_paths or len(relative_paths) > MAX_STAGE_PATHS:
        raise ValueError(f"relative_paths must contain 1 to {MAX_STAGE_PATHS} paths.")
    clean: list[str] = []
    for rp in relative_paths:
        if rp in {".", "-A", "--all", "*"} or "*" in rp or "?" in rp:
            raise ValueError(f"Wildcard or broad pathspec '{rp}' is prohibited.")
        norm_rel, _ = resolve_confined_path(str(repo_path), rp)
        if is_protected_relative_path(norm_rel):
            raise PermissionError(f"Protected file '{norm_rel}' cannot be staged via Sovereign tools.")
        clean.append(norm_rel)
    return clean


def execute_stage(
    *,
    git_executable: Path,
    repo_path: Path,
    relative_paths: list[str],
    sandbox_home: Path,
    empty_hooks_dir: Path,
) -> None:
    assert_no_custom_filters(repo_path)
    clean = validate_stage_paths(repo_path, relative_paths)
    res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="add",
        args=["--", *clean],
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git add failed: {res.stderr.strip()}")


def execute_unstage(
    *,
    git_executable: Path,
    repo_path: Path,
    relative_paths: list[str],
    sandbox_home: Path,
    empty_hooks_dir: Path,
) -> None:
    assert_no_custom_filters(repo_path)
    clean = validate_stage_paths(repo_path, relative_paths)
    res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="restore",
        args=["--staged", "--", *clean],
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git restore --staged failed: {res.stderr.strip()}")
