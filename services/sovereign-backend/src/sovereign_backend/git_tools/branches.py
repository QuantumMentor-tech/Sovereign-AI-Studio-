"""
Local Git branch listing and branch-name validation for Step 54.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from sovereign_backend.git_tools.git_invocation import run_safe_git
from sovereign_backend.git_tools.models import MAX_BRANCH_NAME_CHARS

_VALID_BRANCH_RE = re.compile(r"^[A-Za-z0-9._/-]+$")


class BranchValidationError(ValueError):
    """Raised when a branch name violates Git reference safety rules."""


def validate_local_branch_name(name: str) -> str:
    if not isinstance(name, str) or not name.strip() or len(name) > MAX_BRANCH_NAME_CHARS:
        raise BranchValidationError(f"Branch name must be 1 to {MAX_BRANCH_NAME_CHARS} characters.")
    clean = name.strip()
    if clean.startswith("-") or clean.endswith("/") or clean.endswith(".lock") or clean == "HEAD":
        raise BranchValidationError(f"Invalid branch name '{clean}'.")
    if ".." in clean or "@{" in clean or "//" in clean or not _VALID_BRANCH_RE.match(clean):
        raise BranchValidationError(f"Branch name '{clean}' contains invalid characters or sequences.")
    if clean.startswith(("origin/", "refs/")):
        raise BranchValidationError("Remote or full ref namespaces are prohibited.")
    return clean


def list_local_branches(
    *,
    git_executable: Path,
    repo_path: Path,
    sandbox_home: Path,
    empty_hooks_dir: Path,
) -> list[dict[str, Any]]:
    res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="for-each-ref",
        args=["--format=%(refname:short)%09%(objectname:short)%09%(HEAD)", "refs/heads"],
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git for-each-ref failed: {res.stderr.strip()}")
    branches: list[dict[str, Any]] = []
    for line in res.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        branches.append({
            "name": parts[0],
            "short_commit": parts[1] if len(parts) > 1 else "",
            "is_current": (parts[2].strip() == "*") if len(parts) > 2 else False,
        })
    return branches
