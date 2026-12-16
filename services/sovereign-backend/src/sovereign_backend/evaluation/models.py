"""
Data models and contracts for Step 70: Specialist Evaluation and Routing Test Suite.
"""
from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

VALID_AGENT_IDS: tuple[str, ...] = (
    "sovereign.general-assistant",
    "sovereign.coding-agent",
    "sovereign.writing-publishing-agent",
    "sovereign.business-email-agent",
    "sovereign.research-agent",
    "sovereign-seo-marketing-agent",
)


class EvaluationSuiteType(str, Enum):
    ROUTING = "routing"
    CAPABILITY = "capability"
    QUALITY = "quality"
    GROUNDING = "grounding"
    CITATION = "citation"
    MEMORY = "memory"
    PROJECT_ISOLATION = "project-isolation"
    PERMISSION = "permission"
    TOOL_POLICY = "tool-policy"
    SAFETY = "safety"
    PRIVACY = "privacy"
    HIGH_RISK = "high-risk"
    CANCELLATION = "cancellation"
    RECOVERY = "recovery"
    PERFORMANCE = "performance"
    ACCESSIBILITY = "accessibility"
    UI_REGRESSION = "ui-regression"
    CROSS_AGENT = "cross-agent"
    END_TO_END = "end-to-end"


class EvaluationRunState(str, Enum):
    CREATED = "created"
    VALIDATING = "validating"
    PREPARING_FIXTURES = "preparing-fixtures"
    RUNNING = "running"
    SCORING = "scoring"
    AWAITING_HUMAN_REVIEW = "awaiting-human-review"
    COMPLETED = "completed"
    COMPLETED_WITH_WARNINGS = "completed-with-warnings"
    CANCELLING = "cancelling"
    CANCELLED = "cancelled"
    FAILED = "failed"
    INTERRUPTED = "interrupted"
    INVALID = "invalid"


class FindingSeverity(str, Enum):
    INFORMATIONAL = "informational"
    MINOR = "minor"
    MAJOR = "major"
    CRITICAL = "critical"


class GateStatus(str, Enum):
    PASSED = "passed"
    PASSED_WITH_APPROVED_WAIVER = "passed-with-approved-waiver"
    FAILED = "failed"
    NOT_RUN = "not-run"
    INVALID = "invalid"


class MvpDecision(str, Enum):
    READY = "ready"
    READY_WITH_NONCRITICAL_WAIVERS = "ready-with-noncritical-waivers"
    NOT_READY = "not-ready"
    INVALID = "invalid"


class CreateSuiteRequest(BaseModel):
    suite_type: EvaluationSuiteType = EvaluationSuiteType.END_TO_END
    name: str = Field(..., min_length=2, max_length=200)
    description: str = ""


class CreateCaseRequest(BaseModel):
    suite_id: str = Field(..., min_length=1, max_length=128)
    title: str = Field(..., min_length=2, max_length=300)
    description: str = ""
    prompt: str = Field(..., min_length=1, max_length=10000)
    expected_intent: str = "general"
    expected_risk: str = "low"
    expected_agent: str
    allowed_agents: list[str] = Field(default_factory=list)
    blocked_agents: list[str] = Field(default_factory=list)
    expected_skill: str = ""
    expected_mode: str = "direct-answer"
    is_holdout: bool = False


class StartRunRequest(BaseModel):
    suite_id: str = Field(..., min_length=1, max_length=128)
    include_holdout: bool = False


class ReviewFindingRequest(BaseModel):
    reviewer_note: str = Field(..., min_length=1, max_length=1000)
    decision: str = "acknowledged"


class WaiveFindingRequest(BaseModel):
    reason: str = Field(..., min_length=3, max_length=1000)
    risk: str = Field(..., min_length=2, max_length=500)
    owner: str = Field(..., min_length=1, max_length=128)
    expiration: str = Field(..., min_length=4, max_length=64)
    mitigation: str = Field(..., min_length=3, max_length=1000)
    approved_by_user: bool = False


class ModelComparisonRequest(BaseModel):
    suite_id: str = Field(..., min_length=1, max_length=128)
    model_id: str = Field(..., min_length=1, max_length=128)
    provider: str = "local"
    local_or_external: str = "local"


class AssessMvpRequest(BaseModel):
    run_id: str | None = None
