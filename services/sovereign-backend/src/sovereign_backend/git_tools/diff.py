"""
Bounded Git diff inspection with `--no-ext-diff` and protected-file hiding (Step 54).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from sovereign_backend.git_tools.git_invocation import run_safe_git
from sovereign_backend.git_tools.models import MAX_SINGLE_FILE_DIFF_BYTES
from sovereign_backend.workspace_tools.path_policy import normalize_relative_path
from sovereign_backend.workspace_tools.protected_files import is_protected_relative_path


def get_file_diff(
    *,
    git_executable: Path,
    repo_path: Path,
    relative_path: str,
    staged: bool = False,
    sandbox_home: Path,
    empty_hooks_dir: Path,
) -> dict[str, Any]:
    norm_rel = normalize_relative_path(relative_path)
    if is_protected_relative_path(norm_rel):
        return {
            "relative_path": norm_rel,
            "staged": staged,
            "protected": True,
            "truncated": False,
            "diff_text": "content hidden by security policy",
        }

    args = ["--no-ext-diff", "--no-color"]
    if staged:
        args.append("--cached")
    args.extend(["--", norm_rel])

    res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="diff",
        args=args,
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git diff failed: {res.stderr.strip()}")

    raw = res.stdout
    encoded = raw.encode("utf-8")
    truncated = len(encoded) > MAX_SINGLE_FILE_DIFF_BYTES
    if truncated:
        raw = encoded[:MAX_SINGLE_FILE_DIFF_BYTES].decode("utf-8", errors="ignore")

    return {
        "relative_path": norm_rel,
        "staged": staged,
        "protected": False,
        "truncated": truncated,
        "diff_text": raw,
    }
