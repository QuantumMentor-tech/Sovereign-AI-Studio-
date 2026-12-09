"""
Prompt template Pydantic models — Step 35.
"""
from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, field_validator

from sovereign_backend.prompts.validation import (
    validate_template_content,
    validate_template_description,
    validate_template_name,
)

__all__ = [
    "TemplateKind",
    "TemplateStatus",
    "PromptTemplateCreate",
    "PromptTemplateUpdate",
    "PromptTemplateRevisionAction",
    "PromptTemplateResponse",
    "PromptTemplateListResponse",
]

TemplateKind = Literal["system", "instruction", "user"]
TemplateStatus = Literal["active", "archived"]


class PromptTemplateCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: str
    workspace_id: Optional[str] = None
    name: str
    description: Optional[str] = None
    template_kind: TemplateKind
    content: str

    @field_validator("project_id")
    @classmethod
    def _check_project(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("project_id is required")
        return v

    @field_validator("name")
    @classmethod
    def _check_name(cls, v: str) -> str:
        return validate_template_name(v)

    @field_validator("description")
    @classmethod
    def _check_desc(cls, v: Optional[str]) -> Optional[str]:
        return validate_template_description(v)

    @field_validator("content")
    @classmethod
    def _check_content(cls, v: str) -> str:
        return validate_template_content(v)


class PromptTemplateUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_revision: int
    workspace_id: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    template_kind: Optional[TemplateKind] = None
    content: Optional[str] = None

    @field_validator("expected_revision")
    @classmethod
    def _check_rev(cls, v: int) -> int:
        if v < 1:
            raise ValueError("expected_revision must be >= 1")
        return v

    @field_validator("name")
    @classmethod
    def _check_name(cls, v: Optional[str]) -> Optional[str]:
        return validate_template_name(v) if v is not None else None

    @field_validator("description")
    @classmethod
    def _check_desc(cls, v: Optional[str]) -> Optional[str]:
        return validate_template_description(v)

    @field_validator("content")
    @classmethod
    def _check_content(cls, v: Optional[str]) -> Optional[str]:
        return validate_template_content(v) if v is not None else None


class PromptTemplateRevisionAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int

    @field_validator("expected_revision")
    @classmethod
    def _check_rev(cls, v: int) -> int:
        if v < 1:
            raise ValueError("expected_revision must be >= 1")
        return v


class PromptTemplateResponse(BaseModel):
    model_config = {"frozen": True}

    template_id: str
    project_id: str
    workspace_id: Optional[str] = None
    name: str
    description: Optional[str] = None
    template_kind: TemplateKind
    content: str
    status: TemplateStatus
    revision: int
    created_at: str
    updated_at: str
    archived_at: Optional[str] = None


class PromptTemplateListResponse(BaseModel):
    model_config = {"frozen": True}

    templates: list[PromptTemplateResponse]
    total: int
