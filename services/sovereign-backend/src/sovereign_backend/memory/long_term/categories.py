"""
Category and scope validation for Step 59: User Profile and Long-Term Memory.
"""
from __future__ import annotations

from sovereign_backend.memory.long_term.models import (
    ALLOWED_CATEGORIES,
    CONFIDENCE_LEVELS,
    CONTEXT_ELIGIBILITY_MODES,
    MAX_PRIORITY,
    MIN_PRIORITY,
    PROHIBITED_CATEGORIES,
    SCOPES,
    SOURCE_TYPES,
    VERIFICATION_STATES,
)


class ProhibitedCategoryError(PermissionError):
    """Raised when a strictly prohibited long-term memory category is requested."""


def validate_category(category: str) -> str:
    clean = (category or "").strip().lower()
    if clean in PROHIBITED_CATEGORIES:
        raise ProhibitedCategoryError(
            f"Long-term memory category '{clean}' is strictly prohibited."
        )
    if clean not in ALLOWED_CATEGORIES:
        raise ValueError(f"Unsupported long-term memory category '{clean}'.")
    return clean


def validate_scope(scope: str, scope_target: str | None = None) -> tuple[str, str | None]:
    clean_scope = (scope or "global").strip().lower()
    if clean_scope not in SCOPES:
        raise ValueError(f"Unsupported long-term memory scope '{clean_scope}'.")
    clean_target = (scope_target or "").strip() or None
    if clean_scope == "global":
        return clean_scope, None
    if not clean_target:
        raise ValueError(f"scope_target is required when scope is '{clean_scope}'.")
    return clean_scope, clean_target


def validate_source_type(source_type: str) -> str:
    clean = (source_type or "").strip().lower()
    if clean not in SOURCE_TYPES:
        raise ValueError(f"Unsupported source_type '{clean}'.")
    return clean


def validate_confidence(confidence: str) -> str:
    clean = (confidence or "medium").strip().lower()
    if clean not in CONFIDENCE_LEVELS:
        raise ValueError(f"Unsupported confidence '{clean}'.")
    return clean


def validate_verification_state(state: str) -> str:
    clean = (state or "user-approved").strip().lower()
    if clean not in VERIFICATION_STATES:
        raise ValueError(f"Unsupported verification_state '{clean}'.")
    return clean


def validate_priority(priority: int) -> int:
    if not isinstance(priority, int) or priority < MIN_PRIORITY or priority > MAX_PRIORITY:
        raise ValueError(f"priority must be an integer between {MIN_PRIORITY} and {MAX_PRIORITY}.")
    return priority


def validate_context_eligibility(mode: str) -> str:
    clean = (mode or "automatic").strip().lower()
    if clean not in CONTEXT_ELIGIBILITY_MODES:
        raise ValueError(f"Unsupported context_eligibility '{clean}'.")
    return clean
