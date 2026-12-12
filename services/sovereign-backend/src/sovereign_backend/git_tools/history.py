"""
Read-only Git commit history inspection for Step 54.
Redacts email addresses and bounds commit count.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from sovereign_backend.git_tools.git_invocation import run_safe_git
from sovereign_backend.git_tools.models import DEFAULT_COMMIT_LIMIT, MAX_COMMIT_LIMIT


def _redact_email(email: str) -> str:
    if "@" not in email:
        return "[redacted]"
    _, domain = email.split("@", 1)
    return f"***@{domain}"


def get_commit_history(
    *,
    git_executable: Path,
    repo_path: Path,
    limit: int = DEFAULT_COMMIT_LIMIT,
    sandbox_home: Path,
    empty_hooks_dir: Path,
) -> list[dict[str, Any]]:
    capped = min(max(1, limit), MAX_COMMIT_LIMIT)
    fmt = "%H%x1f%h%x1f%an%x1f%ae%x1f%aI%x1f%cI%x1f%s%x1f%P%x1e"
    res = run_safe_git(
        git_executable=git_executable,
        repo_path=repo_path,
        subcommand="log",
        args=[f"-n{capped}", f"--format={fmt}"],
        sandbox_home=sandbox_home,
        empty_hooks_dir=empty_hooks_dir,
    )
    if res.returncode != 0:
        if "does not have any commits yet" in res.stderr:
            return []
        raise RuntimeError(f"git log failed: {res.stderr.strip()}")

    commits: list[dict[str, Any]] = []
    for rec in res.stdout.split("\x1e"):
        rec = rec.strip("\r\n ")
        if not rec:
            continue
        parts = rec.split("\x1f")
        if len(parts) < 8:
            continue
        commits.append({
            "commit_id": parts[0],
            "short_commit_id": parts[1],
            "author_display_name": parts[2],
            "author_email_redacted": _redact_email(parts[3]),
            "authored_at": parts[4],
            "committed_at": parts[5],
            "subject": parts[6],
            "parent_commit_ids": [p for p in parts[7].split() if p],
        })
    return commits
