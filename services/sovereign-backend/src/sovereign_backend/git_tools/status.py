"""
Read-only Git status inspection for Step 54.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from sovereign_backend.git_tools.git_invocation import run_safe_git
from sovereign_backend.workspace_tools.protected_files import is_protected_relative_path
from sovereign_backend.workspace_tools.text_detection import is_binary_bytes


def get_git_status(
    *,
    git_executable: Path,
    repo_path: Path,
    sandbox_home: Path,
    empty_hooks_dir: Path,
) -> list[dict[str, Any]]:
    res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="status",
        args=["--porcelain=v1", "-z"],
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git status failed: {res.stderr.strip()}")

    entries: list[dict[str, Any]] = []
    tokens = res.stdout.split("\x00")
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if not tok:
            i += 1
            continue
        xy = tok[:2]
        rel = tok[3:]
        renamed_from: str | None = None
        if xy[0] == "R" or xy[1] == "R":
            if i + 1 < len(tokens):
                renamed_from = tokens[i + 1]
                i += 1
        protected = is_protected_relative_path(rel)
        binary = False
        full_p = repo_path / rel
        if not protected and full_p.exists() and full_p.is_file():
            try:
                binary = is_binary_bytes(full_p.read_bytes()[:8192])
            except Exception:
                binary = False
        entries.append({
            "relative_path": rel,
            "index_state": xy[0],
            "worktree_state": xy[1],
            "conflict_state": xy in {"UU", "AA", "DD", "AU", "UA", "DU", "UD"},
            "renamed_from": renamed_from,
            "binary": binary,
            "protected": protected,
        })
        i += 1
    return entries


def get_head_and_branch(
    *,
    git_executable: Path,
    repo_path: Path,
    sandbox_home: Path,
    empty_hooks_dir: Path,
) -> tuple[str | None, str | None]:
    head_res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="rev-parse",
        args=["--verify", "HEAD"],
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    head = head_res.stdout.strip() if head_res.returncode == 0 else None
    br_res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="symbolic-ref",
        args=["--short", "HEAD"],
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    branch = br_res.stdout.strip() if br_res.returncode == 0 else None
    return head, branch
