"""
Project Pydantic models — Step 27.
No filesystem paths, no secret fields, no arbitrary JSON.
"""
from __future__ import annotations
import re
import uuid
from typing import Literal
from pydantic import BaseModel, Field, field_validator

__all__ = [
    "PROJECT_STATUSES", "ProjectStatus",
    "ProjectRecord", "ProjectCreateRequest", "ProjectUpdateRequest",
    "ProjectResponse", "ProjectListResponse",
    "validate_project_name", "validate_description",
]

ProjectStatus = Literal["active", "archived"]
PROJECT_STATUSES: frozenset[str] = frozenset({"active", "archived"})
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")


def validate_project_name(v: str) -> str:
    v = v.strip()
    if not v:
        raise ValueError("name is required")
    if len(v) > 120:
        raise ValueError("name must be at most 120 characters")
    if _CONTROL_RE.search(v):
        raise ValueError("name must not contain control characters")
    if "\n" in v or "\r" in v:
        raise ValueError("name must not contain newlines")
    return v


def validate_description(v: str | None) -> str | None:
    if v is None:
        return None
    v = v.strip()
    if not v:
        return None
    if len(v) > 2000:
        raise ValueError("description must be at most 2000 characters")
    return v


class ProjectRecord(BaseModel):
    model_config = {"frozen": True}
    project_id: str
    name: str
    description: str | None
    status: str
    revision: int
    created_at: str
    updated_at: str
    archived_at: str | None


class ProjectCreateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    name: str
    description: str | None = None

    @field_validator("name")
    @classmethod
    def _val_name(cls, v: str) -> str:
        return validate_project_name(v)

    @field_validator("description", mode="before")
    @classmethod
    def _val_desc(cls, v: object) -> str | None:
        return validate_description(str(v) if v is not None else None)


class ProjectUpdateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    name: str | None = None
    description: str | None = None
    expected_revision: int = Field(ge=1)

    @field_validator("name", mode="before")
    @classmethod
    def _val_name(cls, v: object) -> str | None:
        if v is None:
            return None
        return validate_project_name(str(v))

    @field_validator("description", mode="before")
    @classmethod
    def _val_desc(cls, v: object) -> str | None:
        return validate_description(str(v) if v is not None else None)


class ProjectResponse(BaseModel):
    model_config = {"frozen": True}
    project_id: str
    name: str
    description: str | None
    status: str
    revision: int
    created_at: str
    updated_at: str
    archived_at: str | None


class ProjectListResponse(BaseModel):
    model_config = {"frozen": True}
    projects: list[ProjectResponse]
    count: int
