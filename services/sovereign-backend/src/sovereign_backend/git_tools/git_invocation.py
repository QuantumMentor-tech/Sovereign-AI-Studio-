"""
Safe direct Git invocation (shell=False) for Step 54.
Blocks all remote, destructive, and history-rewriting subcommands.
"""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path

from sovereign_backend.git_tools.git_config_policy import build_isolated_git_config_args
from sovereign_backend.git_tools.git_environment import build_sanitized_git_env

BLOCKED_GIT_SUBCOMMANDS: frozenset[str] = frozenset({
    "clone",
    "fetch",
    "pull",
    "push",
    "remote",
    "ls-remote",
    "submodule",
    "lfs",
    "clean",
    "reset",
    "rebase",
    "merge",
    "cherry-pick",
    "stash",
    "worktree",
    "config",
    "filter-branch",
    "gc",
})


class GitInvocationPolicyError(PermissionError):
    """Raised when a blocked or unsafe Git subcommand or argument is attempted."""


@dataclass(frozen=True)
class GitCommandResult:
    returncode: int
    stdout: str
    stderr: str


def run_safe_git(
    *,
    git_executable: Path,
    repo_path: Path,
    subcommand: str,
    args: list[str],
    sandbox_home: Path,
    empty_hooks_dir: Path,
    timeout_seconds: int = 30,
) -> GitCommandResult:
    if subcommand in BLOCKED_GIT_SUBCOMMANDS:
        if not (
            subcommand == "config"
            and args in (["--local", "--get", "user.name"], ["--local", "--get", "user.email"])
        ):
            raise GitInvocationPolicyError(f"Git subcommand '{subcommand}' is prohibited in Step 54.")

    cfg_args = build_isolated_git_config_args(empty_hooks_dir=empty_hooks_dir)
    argv = [
        str(git_executable),
        *cfg_args,
        "-C",
        str(repo_path),
        subcommand,
        *args,
    ]
    env = build_sanitized_git_env(git_temp_home=sandbox_home)
    proc = subprocess.run(
        argv,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=timeout_seconds,
        shell=False,
        check=False,
    )
    return GitCommandResult(
        returncode=proc.returncode,
        stdout=proc.stdout or "",
        stderr=proc.stderr or "",
    )
