"""
Preferences Pydantic models — Step 26.
Approved fields only. No arbitrary keys. No secrets.
"""
from __future__ import annotations
import re
from typing import Literal
from pydantic import BaseModel, Field, field_validator, model_validator

__all__ = [
    "PREFERENCES_ID", "APPROVED_MOTION_VALUES", "APPROVED_ROUTE_IDS",
    "PreferencesRecord", "PreferencesPatchRequest", "PreferencesResponse",
    "validate_motion_preference", "validate_route_id",
]

PREFERENCES_ID: str = "local-preferences"
MotionPreference = Literal["system", "reduced", "full"]
APPROVED_MOTION_VALUES: frozenset[str] = frozenset({"system", "reduced", "full"})

# Route IDs from the navigation registry
APPROVED_ROUTE_IDS: frozenset[str] = frozenset({
    "home", "workspaces", "agents", "models",
    "knowledge", "tools", "model-lab", "activity", "settings",
})

_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")


def validate_motion_preference(v: str) -> str:
    if v not in APPROVED_MOTION_VALUES:
        raise ValueError(f"motion_preference must be one of {sorted(APPROVED_MOTION_VALUES)}")
    return v


def validate_route_id(v: str | None) -> str | None:
    if v is None:
        return None
    v = v.strip()
    if not v:
        return "home"
    if "/" in v or "\\" in v or "?" in v or "#" in v:
        raise ValueError("last_route_id must not contain slashes, query strings, or fragments")
    if _CONTROL_RE.search(v):
        raise ValueError("last_route_id must not contain control characters")
    if v not in APPROVED_ROUTE_IDS:
        raise ValueError(f"last_route_id must be a known route ID, got: {v!r}")
    return v


class PreferencesRecord(BaseModel):
    """Internal preferences record from database."""
    model_config = {"frozen": True}
    preferences_id: str
    onboarding_completed: bool
    sidebar_collapsed: bool
    restore_last_route: bool
    last_route_id: str | None
    motion_preference: str
    revision: int
    created_at: str
    updated_at: str


class PreferencesPatchRequest(BaseModel):
    """Validated PATCH request body. All fields optional except expected_revision."""
    model_config = {"extra": "forbid"}
    onboarding_completed: bool | None = None
    sidebar_collapsed: bool | None = None
    restore_last_route: bool | None = None
    last_route_id: str | None = None
    motion_preference: str | None = None
    expected_revision: int = Field(ge=1)

    @field_validator("motion_preference")
    @classmethod
    def _val_motion(cls, v: str | None) -> str | None:
        if v is None:
            return None
        return validate_motion_preference(v)

    @field_validator("last_route_id")
    @classmethod
    def _val_route(cls, v: str | None) -> str | None:
        return validate_route_id(v)


class PreferencesResponse(BaseModel):
    """Safe preferences response."""
    model_config = {"frozen": True}
    preferences_id: str
    onboarding_completed: bool
    sidebar_collapsed: bool
    restore_last_route: bool
    last_route_id: str | None
    motion_preference: str
    revision: int
    updated_at: str
