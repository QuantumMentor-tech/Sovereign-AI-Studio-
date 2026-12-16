"""
Versioned category registry for Step 60: Project and Workspace Memory.
"""
from __future__ import annotations

from dataclasses import dataclass

from sovereign_backend.memory.project.models import (
    CONTEXT_ELIGIBILITY_MODES,
    MAX_PRIORITY,
    MIN_PRIORITY,
    PROJECT_CATEGORIES,
    SOURCE_TYPES,
    UNAVAILABLE_SOURCE_TYPES,
)


@dataclass(frozen=True)
class CategorySpec:
    name: str
    default_priority: int
    default_eligibility: str
    requires_workspace_or_repo: bool = False
    max_summary_chars: int = 4000
    staleness_policy: str = "reference-and-revision"


_SPECS: dict[str, CategorySpec] = {
    cat: CategorySpec(
        name=cat,
        default_priority=(
            5 if cat in {"security-rule", "privacy-rule", "do-not-change-rule"} else
            4 if cat in {"architecture-decision", "technology-choice", "ui-ux-rule", "deployment-rule"} else
            2 if cat in {"error-and-resolution", "open-question"} else
            3
        ),
        default_eligibility=(
            "automatic" if cat in {"security-rule", "privacy-rule", "do-not-change-rule", "project-goal"} else
            "manual-only" if cat in {"error-and-resolution"} else
            "task-matched"
        ),
        requires_workspace_or_repo=(cat in {"file-role", "directory-role", "repository-reference"}),
    )
    for cat in PROJECT_CATEGORIES
}


def get_category_spec(category: str) -> CategorySpec:
    clean = (category or "").strip().lower()
    if clean not in _SPECS:
        raise ValueError(f"Unsupported project memory category '{clean}'.")
    return _SPECS[clean]


def validate_source_type(source_type: str) -> str:
    clean = (source_type or "manual").strip().lower()
    if clean in UNAVAILABLE_SOURCE_TYPES:
        raise PermissionError(
            f"Source type '{clean}' is unavailable until Step 61."
        )
    if clean not in SOURCE_TYPES:
        raise ValueError(f"Unsupported project memory source_type '{clean}'.")
    return clean


def validate_priority(priority: int) -> int:
    if not isinstance(priority, int) or priority < MIN_PRIORITY or priority > MAX_PRIORITY:
        raise ValueError(f"priority must be an integer between {MIN_PRIORITY} and {MAX_PRIORITY}.")
    return priority


def validate_context_eligibility(mode: str | None, category: str) -> str:
    spec = get_category_spec(category)
    if not mode:
        return spec.default_eligibility
    clean = mode.strip().lower()
    if clean not in CONTEXT_ELIGIBILITY_MODES:
        raise ValueError(f"Unsupported context_eligibility '{clean}'.")
    return clean
