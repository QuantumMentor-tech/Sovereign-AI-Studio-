"""
UI/UX preservation policy checks for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations


def check_ui_policy(files: list[str]) -> list[str]:
    warnings: list[str] = []
    for f in files:
        norm = f.replace("\\", "/").lower()
        if norm.endswith(".tsx") or norm.endswith(".css") or "/renderer/" in norm:
            warnings.append(
                f"UI file touched ({f}): verify dark theme, currentColor icons, 900x600, 200% zoom, and visual evidence."
            )
    return warnings
