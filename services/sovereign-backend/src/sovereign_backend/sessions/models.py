"""
Generation session, message, context-plan, and run Pydantic models — Step 35.
"""
from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, field_validator

from sovereign_backend.prompts.validation import validate_safe_text

__all__ = [
    "SessionStatus",
    "ContextStrategy",
    "MessageRole",
    "MessageStatus",
    "TokenEstimateConfidence",
    "SESSION_LIMITS",
    "GenerationSessionCreate",
    "GenerationSessionUpdate",
    "SessionRevisionAction",
    "GenerationSessionResponse",
    "GenerationSessionListResponse",
    "SessionMessageResponse",
    "SessionMessageListResponse",
    "ContextPreviewRequest",
    "ContextPlanResult",
    "SessionGenerateRequest",
    "SessionGenerationRunResponse",
    "SessionGenerateResult",
]

SessionStatus = Literal["active", "archived"]
ContextStrategy = Literal["automatic-window", "recent-messages", "manual-selection"]
MessageRole = Literal["system", "user", "assistant"]
MessageStatus = Literal["committed", "superseded"]
TokenEstimateConfidence = Literal["verified", "reported", "inferred", "unknown"]

SESSION_LIMITS = {
    "title_max": 160,
    "system_instruction_max": 16_000,
    "message_content_max": 32_000,
    "max_persisted_messages": 500,
    "max_persisted_content_bytes": 4 * 1024 * 1024,
    "max_sessions_per_list": 100,
    "max_context_preview_messages": 500,
}


class GenerationSessionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_id: str
    workspace_id: Optional[str] = None
    model_id: str
    model_profile_id: str
    title: str = "Untitled Session"
    system_instruction: Optional[str] = None
    prompt_template_id: Optional[str] = None
    generation_preset_id: Optional[str] = None
    context_strategy: ContextStrategy = "automatic-window"

    @field_validator("project_id", "model_id", "model_profile_id")
    @classmethod
    def _check_required_id(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Required identifier must not be empty")
        return v

    @field_validator("title")
    @classmethod
    def _check_title(cls, v: str) -> str:
        cleaned = v.strip() or "Untitled Session"
        return validate_safe_text(cleaned, "Session title", SESSION_LIMITS["title_max"], min_len=1)

    @field_validator("system_instruction")
    @classmethod
    def _check_sys(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return validate_safe_text(v, "System instruction", SESSION_LIMITS["system_instruction_max"], min_len=0)


class GenerationSessionUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_revision: int
    workspace_id: Optional[str] = None
    clear_workspace: bool = False
    model_id: Optional[str] = None
    model_profile_id: Optional[str] = None
    title: Optional[str] = None
    system_instruction: Optional[str] = None
    clear_system_instruction: bool = False
    prompt_template_id: Optional[str] = None
    clear_prompt_template: bool = False
    generation_preset_id: Optional[str] = None
    clear_generation_preset: bool = False
    context_strategy: Optional[ContextStrategy] = None

    @field_validator("expected_revision")
    @classmethod
    def _check_rev(cls, v: int) -> int:
        if v < 1:
            raise ValueError("expected_revision must be >= 1")
        return v

    @field_validator("title")
    @classmethod
    def _check_title(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return validate_safe_text(v.strip(), "Session title", SESSION_LIMITS["title_max"], min_len=1)

    @field_validator("system_instruction")
    @classmethod
    def _check_sys(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return validate_safe_text(v, "System instruction", SESSION_LIMITS["system_instruction_max"], min_len=0)


class SessionRevisionAction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int

    @field_validator("expected_revision")
    @classmethod
    def _check_rev(cls, v: int) -> int:
        if v < 1:
            raise ValueError("expected_revision must be >= 1")
        return v


class GenerationSessionResponse(BaseModel):
    model_config = {"frozen": True}

    session_id: str
    project_id: str
    workspace_id: Optional[str] = None
    model_id: str
    model_profile_id: str
    title: str
    system_instruction: Optional[str] = None
    prompt_template_id: Optional[str] = None
    generation_preset_id: Optional[str] = None
    context_strategy: ContextStrategy
    status: SessionStatus
    revision: int
    created_at: str
    updated_at: str
    archived_at: Optional[str] = None
    last_message_at: Optional[str] = None


class GenerationSessionListResponse(BaseModel):
    model_config = {"frozen": True}

    sessions: list[GenerationSessionResponse]
    total: int


class SessionMessageResponse(BaseModel):
    model_config = {"frozen": True}

    message_id: str
    session_id: str
    role: MessageRole
    content: str
    sequence_number: int
    status: MessageStatus
    generation_run_id: Optional[str] = None
    token_estimate: int
    token_estimate_confidence: TokenEstimateConfidence
    created_at: str
    updated_at: str


class SessionMessageListResponse(BaseModel):
    model_config = {"frozen": True}

    messages: list[SessionMessageResponse]
    total: int


class ContextPreviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    draft_content: Optional[str] = None
    context_strategy: Optional[ContextStrategy] = None
    recent_message_count: Optional[int] = None
    selected_message_ids: Optional[list[str]] = None
    generation_preset_id: Optional[str] = None
    prompt_template_id: Optional[str] = None

    @field_validator("draft_content")
    @classmethod
    def _check_draft(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        return validate_safe_text(v, "Draft content", SESSION_LIMITS["message_content_max"], min_len=0)

    @field_validator("recent_message_count")
    @classmethod
    def _check_recent_count(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 1 or v > SESSION_LIMITS["max_context_preview_messages"]):
            raise ValueError(f"recent_message_count must be between 1 and {SESSION_LIMITS['max_context_preview_messages']}")
        return v


class ContextPlanResult(BaseModel):
    model_config = {"frozen": True}

    effective_context_limit: int
    reserved_generation_tokens: int
    estimated_input_tokens: int
    remaining_tokens: int
    included_message_ids: list[str]
    excluded_message_ids: list[str]
    truncation_required: bool
    warnings: list[str]
    estimation_confidence: TokenEstimateConfidence


class SessionGenerateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    content: str
    expected_revision: Optional[int] = None
    generation_preset_id: Optional[str] = None
    prompt_template_id: Optional[str] = None
    context_strategy: Optional[ContextStrategy] = None
    recent_message_count: Optional[int] = None
    selected_message_ids: Optional[list[str]] = None

    @field_validator("content")
    @classmethod
    def _check_content(cls, v: str) -> str:
        validate_safe_text(v, "Message content", SESSION_LIMITS["message_content_max"], min_len=1)
        if not v.strip():
            raise ValueError("Message content must not be blank")
        return v


class SessionGenerationRunResponse(BaseModel):
    model_config = {"frozen": True}

    generation_run_id: str
    session_id: str
    user_message_id: str
    assistant_message_id: Optional[str] = None
    model_id: str
    model_profile_id: str
    generation_preset_id: Optional[str] = None
    status: str
    finish_reason: Optional[str] = None
    estimated_input_tokens: Optional[int] = None
    generated_token_count: Optional[int] = None
    duration_ms: Optional[int] = None
    failure_code: Optional[str] = None
    created_at: str
    completed_at: Optional[str] = None


class SessionGenerateResult(BaseModel):
    model_config = {"frozen": True}

    session: GenerationSessionResponse
    user_message: SessionMessageResponse
    assistant_message: Optional[SessionMessageResponse] = None
    generation_run: SessionGenerationRunResponse
    context_plan: ContextPlanResult
