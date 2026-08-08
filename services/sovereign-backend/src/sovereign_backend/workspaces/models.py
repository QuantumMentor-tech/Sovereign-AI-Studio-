"""
Workspace Pydantic models — Step 27.
No filesystem paths, no shell commands, no model/dataset references.
"""
from __future__ import annotations
import re
from typing import Literal
from pydantic import BaseModel, Field, field_validator

__all__ = [
    "WORKSPACE_STATUSES", "WORKSPACE_TYPES", "WorkspaceStatus", "WorkspaceType",
    "WorkspaceRecord", "WorkspaceCreateRequest", "WorkspaceUpdateRequest",
    "WorkspaceResponse", "WorkspaceListResponse",
    "SelectionRecord", "SelectionUpdateRequest", "SelectionResponse",
    "SELECTION_ID",
]

WorkspaceStatus = Literal["active", "archived"]
WorkspaceType = Literal["general", "development", "research", "documentation", "testing"]
WORKSPACE_STATUSES: frozenset[str] = frozenset({"active", "archived"})
WORKSPACE_TYPES: frozenset[str] = frozenset({"general", "development", "research", "documentation", "testing"})
SELECTION_ID: str = "local-selection"
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")


def validate_workspace_name(v: str) -> str:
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


class WorkspaceRecord(BaseModel):
    model_config = {"frozen": True}
    workspace_id: str
    project_id: str
    name: str
    description: str | None
    workspace_type: str
    status: str
    revision: int
    created_at: str
    updated_at: str
    archived_at: str | None


class WorkspaceCreateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    name: str
    description: str | None = None
    workspace_type: str = "general"

    @field_validator("name")
    @classmethod
    def _val_name(cls, v: str) -> str:
        return validate_workspace_name(v)

    @field_validator("description", mode="before")
    @classmethod
    def _val_desc(cls, v: object) -> str | None:
        return validate_description(str(v) if v is not None else None)

    @field_validator("workspace_type")
    @classmethod
    def _val_type(cls, v: str) -> str:
        if v not in WORKSPACE_TYPES:
            raise ValueError(f"workspace_type must be one of {sorted(WORKSPACE_TYPES)}")
        return v


class WorkspaceUpdateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    name: str | None = None
    description: str | None = None
    expected_revision: int = Field(ge=1)

    @field_validator("name", mode="before")
    @classmethod
    def _val_name(cls, v: object) -> str | None:
        if v is None:
            return None
        return validate_workspace_name(str(v))

    @field_validator("description", mode="before")
    @classmethod
    def _val_desc(cls, v: object) -> str | None:
        return validate_description(str(v) if v is not None else None)


class WorkspaceResponse(BaseModel):
    model_config = {"frozen": True}
    workspace_id: str
    project_id: str
    name: str
    description: str | None
    workspace_type: str
    status: str
    revision: int
    created_at: str
    updated_at: str
    archived_at: str | None


class WorkspaceListResponse(BaseModel):
    model_config = {"frozen": True}
    workspaces: list[WorkspaceResponse]
    count: int


class SelectionRecord(BaseModel):
    model_config = {"frozen": True}
    selection_id: str
    active_project_id: str | None
    active_workspace_id: str | None
    revision: int
    updated_at: str


class SelectionUpdateRequest(BaseModel):
    model_config = {"extra": "forbid"}
    active_project_id: str | None = None
    active_workspace_id: str | None = None
    expected_revision: int = Field(ge=1)


class SelectionResponse(BaseModel):
    model_config = {"frozen": True}
    active_project_id: str | None
    active_workspace_id: str | None
    revision: int
    updated_at: str
