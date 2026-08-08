"""
Profile Pydantic models — Step 26.
Strict validation. No secrets. No email. No avatar. No location.
"""
from __future__ import annotations
import re
from pydantic import BaseModel, Field, field_validator, model_validator

__all__ = [
    "PROFILE_ID", "ProfileRecord", "ProfileUpdateRequest", "ProfileResponse",
    "validate_display_name", "validate_preferred_name", "validate_locale", "validate_time_zone",
]

PROFILE_ID: str = "local-user"

# BCP 47-compatible locale pattern: 2-3 letter language, optional region/script
_LOCALE_RE = re.compile(r"^[a-zA-Z]{2,3}(?:[-_][a-zA-Z0-9]{2,8})*$")
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")


def validate_display_name(v: str | None) -> str | None:
    if v is None:
        return None
    v = v.strip()
    if not v:
        return None
    if len(v) > 80:
        raise ValueError("display_name must be at most 80 characters")
    if _CONTROL_RE.search(v):
        raise ValueError("display_name must not contain control characters")
    if "\n" in v or "\r" in v:
        raise ValueError("display_name must not contain newlines")
    return v


def validate_preferred_name(v: str | None) -> str | None:
    if v is None:
        return None
    v = v.strip()
    if not v:
        return None
    if len(v) > 50:
        raise ValueError("preferred_name must be at most 50 characters")
    if _CONTROL_RE.search(v):
        raise ValueError("preferred_name must not contain control characters")
    if "\n" in v or "\r" in v:
        raise ValueError("preferred_name must not contain newlines")
    return v


def validate_locale(v: str) -> str:
    v = v.strip()
    if not v:
        raise ValueError("locale is required")
    if len(v) > 35:
        raise ValueError("locale must be at most 35 characters")
    if "/" in v or "\\" in v:
        raise ValueError("locale must not contain path separators")
    if _CONTROL_RE.search(v):
        raise ValueError("locale must not contain control characters")
    if not _LOCALE_RE.match(v):
        raise ValueError("locale must be a valid BCP 47 language tag (e.g. en, en-US, zh-Hans)")
    return v


def validate_time_zone(v: str) -> str:
    v = v.strip()
    if not v:
        raise ValueError("time_zone is required")
    if len(v) > 100:
        raise ValueError("time_zone must be at most 100 characters")
    # Conservative IANA timezone format validation
    # Accepts: UTC, GMT, "Area/City", "Area/Sub_area/City"
    # Rejects arbitrary offsets like UTC+05:30
    _TZ_RE = re.compile(r"^(?:UTC|GMT|[A-Za-z]+(?:/[A-Za-z0-9_\-+]+){0,2})$")
    if not _TZ_RE.match(v):
        raise ValueError(f"time_zone must be a valid IANA timezone identifier, got: {v!r}")
    # Reject pure numeric offsets
    if re.match(r"^[A-Za-z]+[+-]\d", v):
        raise ValueError(f"time_zone must be a named IANA timezone, not an offset: {v!r}")
    return v


class ProfileRecord(BaseModel):
    """Internal profile record from database."""
    model_config = {"frozen": True}
    profile_id: str
    display_name: str | None
    preferred_name: str | None
    locale: str
    time_zone: str
    revision: int
    created_at: str
    updated_at: str


class ProfileUpdateRequest(BaseModel):
    """Validated PUT request body for profile update."""
    model_config = {"extra": "forbid"}
    display_name: str | None = Field(default=None)
    preferred_name: str | None = Field(default=None)
    locale: str = Field(default="en")
    time_zone: str = Field(default="UTC")
    expected_revision: int = Field(ge=1, description="Optimistic concurrency revision")

    @field_validator("display_name", mode="before")
    @classmethod
    def _val_display(cls, v: object) -> str | None:
        return validate_display_name(str(v) if v is not None else None)

    @field_validator("preferred_name", mode="before")
    @classmethod
    def _val_preferred(cls, v: object) -> str | None:
        return validate_preferred_name(str(v) if v is not None else None)

    @field_validator("locale")
    @classmethod
    def _val_locale(cls, v: str) -> str:
        return validate_locale(v)

    @field_validator("time_zone")
    @classmethod
    def _val_tz(cls, v: str) -> str:
        return validate_time_zone(v)


class ProfileResponse(BaseModel):
    """Safe profile response. No database path, no internal IDs beyond profile_id."""
    model_config = {"frozen": True}
    profile_id: str
    display_name: str | None
    preferred_name: str | None
    locale: str
    time_zone: str
    revision: int
    updated_at: str
