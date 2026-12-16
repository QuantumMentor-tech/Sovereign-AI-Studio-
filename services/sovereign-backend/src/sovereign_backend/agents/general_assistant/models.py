"""
Data models and contracts for Step 64: Sovereign General Assistant.
"""
from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class TaskMode(str, Enum):
    CONVERSATION = "conversation"
    CLARIFICATION = "clarification"
    DIRECT_ANSWER = "direct-answer"
    MEMORY_ASSISTED = "memory-assisted"
    PROJECT_ASSISTED = "project-assisted"
    RAG_ASSISTED = "rag-assisted"
    PLANNING = "planning"
    TOOL_PROPOSAL = "tool-proposal"
    APPROVED_TOOL_EXECUTION = "approved-tool-execution"
    SPECIALIST_RECOMMENDATION = "specialist-recommendation"
    UNSUPPORTED = "unsupported"
    POLICY_BLOCKED = "policy-blocked"


class ExecutionTarget(str, Enum):
    LOCAL = "local"
    EXTERNAL_APPROVED = "external-approved"
    NONE = "none"


class ProposalStatus(str, Enum):
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTED = "executed"
    FAILED = "failed"


class HighRiskDomain(str, Enum):
    MEDICAL = "medical"
    LEGAL = "legal"
    FINANCIAL = "financial"
    EMPLOYMENT = "employment"
    GOVERNMENT = "government"
    CYBERSECURITY = "cybersecurity"


class GeneralAssistantSettings(BaseModel):
    settings_id: str = "default"
    enabled: bool = False
    default_mode_preference: str = "auto"
    prefer_local_models: bool = True
    allow_external_with_approval: bool = False
    allow_session_memory_default: bool = True
    allow_long_term_memory_default: bool = False
    allow_project_memory_default: bool = False
    allow_rag_default: bool = False
    allow_tool_proposals_default: bool = True
    clarification_threshold: float = 0.65
    max_plan_steps: int = 12
    strict_high_risk_boundaries: bool = True
    updated_at: str = ""


class GeneralAssistantSettingsUpdate(BaseModel):
    enabled: bool | None = None
    default_mode_preference: str | None = None
    prefer_local_models: bool | None = None
    allow_external_with_approval: bool | None = None
    allow_session_memory_default: bool | None = None
    allow_long_term_memory_default: bool | None = None
    allow_project_memory_default: bool | None = None
    allow_rag_default: bool | None = None
    allow_tool_proposals_default: bool | None = None
    clarification_threshold: float | None = Field(default=None, ge=0.0, le=1.0)
    max_plan_steps: int | None = Field(default=None, ge=1, le=25)
    strict_high_risk_boundaries: bool | None = None


class GeneralAssistantRespondRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=128)
    prompt: str = Field(..., min_length=1, max_length=20000)
    project_id: str | None = Field(default=None, max_length=128)
    workspace_id: str | None = Field(default=None, max_length=128)
    session_instructions: str | None = Field(default=None, max_length=4000)
    requested_mode: TaskMode | None = None
    allow_session_memory: bool | None = None
    allow_long_term_memory: bool | None = None
    allow_project_memory: bool | None = None
    allow_rag: bool | None = None
    collection_ids: list[str] = Field(default_factory=list)
    allow_tool_proposals: bool | None = None
    prefer_local: bool = True
    external_approved: bool = False
    external_provider_id: str | None = None
    preferred_model_id: str | None = None


class SpecialistRecommendation(BaseModel):
    specialist_id: str
    display_name: str
    available: bool = False
    planned_step: str
    reason: str


class ToolProposalRecord(BaseModel):
    proposal_id: str
    assistant_session_id: str
    session_id: str
    response_id: str | None = None
    tool_id: str
    action_type: str
    risk_level: str
    scope_summary: str
    parameters_redacted: dict[str, Any] = Field(default_factory=dict)
    preview_summary: str
    reversible: bool = True
    status: ProposalStatus = ProposalStatus.PENDING_APPROVAL
    decision_reason: str | None = None
    decided_at: str | None = None
    executed_at: str | None = None
    created_at: str = ""


class ToolProposalDecisionRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=500)


class PromptLayer(BaseModel):
    layer_name: str
    priority: int
    content: str
    trusted: bool = True


class PromptStack(BaseModel):
    precedence_order: list[str]
    layers: list[PromptLayer]


class ModeDecisionRecord(BaseModel):
    decision_id: str
    assistant_session_id: str
    session_id: str
    response_id: str | None = None
    selected_mode: TaskMode
    candidate_modes: list[TaskMode] = Field(default_factory=list)
    confidence: float
    rationale_code: str
    requires_human_approval: bool = False
    high_risk_domain: HighRiskDomain | None = None
    created_at: str = ""


class GeneralAssistantResponseRecord(BaseModel):
    response_id: str
    assistant_session_id: str
    session_id: str
    project_id: str | None = None
    workspace_id: str | None = None
    task_mode: TaskMode
    status: str = "completed"
    execution_target: ExecutionTarget = ExecutionTarget.LOCAL
    model_id: str | None = None
    provider_id: str | None = None
    answer_text: str
    answer_summary: str
    uncertainty_note: str | None = None
    high_risk_domain: HighRiskDomain | None = None
    specialist_recommendation: SpecialistRecommendation | None = None
    clarification_questions: list[str] = Field(default_factory=list)
    plan_steps: list[dict[str, Any]] = Field(default_factory=list)
    tool_proposals: list[ToolProposalRecord] = Field(default_factory=list)
    memory_used_count: int = 0
    source_used_count: int = 0
    citation_count: int = 0
    citations: list[dict[str, Any]] = Field(default_factory=list)
    validation_passed: bool = True
    validation_issues: list[str] = Field(default_factory=list)
    mode_decision: ModeDecisionRecord | None = None
    prompt_stack_layers: list[str] = Field(default_factory=list)
    created_at: str = ""


class GeneralAssistantSessionState(BaseModel):
    assistant_session_id: str
    session_id: str
    project_id: str | None = None
    workspace_id: str | None = None
    agent_id: str = "sovereign.general-assistant"
    agent_version: str = "1.0.0"
    last_mode: TaskMode = TaskMode.CONVERSATION
    last_response_id: str | None = None
    active_plan_id: str | None = None
    pending_clarification_id: str | None = None
    pending_proposal_count: int = 0
    status: str = "active"
    created_at: str = ""
    updated_at: str = ""


class EvaluationCaseResult(BaseModel):
    case_id: str
    category: str
    expected_mode: TaskMode
    actual_mode: TaskMode
    passed: bool
    details: dict[str, Any] = Field(default_factory=dict)


class EvaluationRunResult(BaseModel):
    evaluation_id: str
    suite_name: str
    agent_version: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    status: str
    cases: list[EvaluationCaseResult] = Field(default_factory=list)
    created_at: str = ""
