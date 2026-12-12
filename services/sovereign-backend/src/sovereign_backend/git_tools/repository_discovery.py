"""
Local Git repository discovery within an approved workspace root (Step 54).
"""
from __future__ import annotations

from pathlib import Path

from sovereign_backend.workspace_tools.symlink_policy import is_reparse_or_symlink


def discover_git_repos_in_workspace(workspace_root: Path, *, max_depth: int = 3) -> list[str]:
    root = workspace_root.resolve(strict=True)
    found: list[str] = []

    def walk(cur: Path, depth: int) -> None:
        if depth > max_depth or is_reparse_or_symlink(cur):
            return
        if (cur / ".git").is_dir() and not is_reparse_or_symlink(cur / ".git"):
            rel = cur.relative_to(root).as_posix()
            found.append("" if rel == "." else rel)
            return
        for child in sorted(cur.iterdir(), key=lambda p: p.name.lower()):
            if child.is_dir() and not child.name.startswith(".") and not is_reparse_or_symlink(child):
                walk(child, depth + 1)

    walk(root, 0)
    return found
