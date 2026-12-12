"""
Unified diff generation for Step 52 change proposals.
"""
from __future__ import annotations

import difflib


def build_unified_diff(
    *,
    relative_path: str,
    old_text: str,
    new_text: str,
) -> tuple[str, int]:
    old_lines = old_text.splitlines(keepends=True)
    new_lines = new_text.splitlines(keepends=True)
    diff_lines = list(
        difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{relative_path}",
            tofile=f"b/{relative_path}",
        )
    )
    changed = sum(
        1
        for line in diff_lines
        if (line.startswith("+") or line.startswith("-"))
        and not line.startswith("+++")
        and not line.startswith("---")
    )
    return "".join(diff_lines), changed
