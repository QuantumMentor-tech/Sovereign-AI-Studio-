"""
Conflict classification helpers for Step 60: Project and Workspace Memory.
"""
from __future__ import annotations

_CATEGORY_CONFLICT_MAP = {
    "architecture-decision": "decision-conflict",
    "technology-choice": "technology-conflict",
    "dependency-decision": "technology-conflict",
    "approved-command": "command-conflict",
    "file-role": "path-conflict",
    "directory-role": "path-conflict",
    "ui-ux-rule": "ui-rule-conflict",
    "security-rule": "security-conflict",
    "privacy-rule": "security-conflict",
}


def classify_project_conflict(category: str) -> str:
    return _CATEGORY_CONFLICT_MAP.get(category, "scope-conflict")
