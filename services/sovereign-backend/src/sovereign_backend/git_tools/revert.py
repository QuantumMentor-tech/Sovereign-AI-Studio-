"""
Safe local commit revert (creates new revert commit, no history rewriting) for Step 54.
"""
from __future__ import annotations

from pathlib import Path

from sovereign_backend.git_tools.filter_policy import assert_no_custom_filters
from sovereign_backend.git_tools.git_invocation import run_safe_git
from sovereign_backend.git_tools.status import get_git_status


def execute_local_revert(
    *,
    git_executable: Path,
    repo_path: Path,
    commit_id: str,
    sandbox_home: Path,
    empty_hooks_dir: Path,
) -> None:
    assert_no_custom_filters(repo_path)
    entries = get_git_status(
        git_executable=git_executable,
        repo_path=repo_path,
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    if entries:
        raise ValueError("Repository worktree and index must be clean before reverting a commit.")

    res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="revert",
        args=["--no-edit", commit_id],
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git revert failed: {res.stderr.strip()}")
