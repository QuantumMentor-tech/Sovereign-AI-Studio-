"""
Domain models and vocabularies for Phase 8 Step 44:
Intent Classification and Task Routing.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

RequestOrigin = Literal[
    "session-composer",
    "dashboard-action",
    "workspace-action",
    "future-agent-request",
    "test-fixture",
]

RequestedOutputKind = Literal[
    "text-response",
    "structured-data",
    "code",
    "document-draft",
    "research-summary",
    "classification",
    "plan",
    "unknown",
]

TaskRequestStatus = Literal["active", "superseded", "archived"]

IntentCategory = Literal[
    "general-conversation",
    "question-answering",
    "research",
    "coding",
    "writing",
    "editing",
    "summarization",
    "translation",
    "data-analysis",
    "planning",
    "business-communication",
    "email-assistance",
    "seo-marketing",
    "model-development",
    "dataset-work",
    "project-management",
    "system-configuration",
    "provider-configuration",
    "sensitive-data-handling",
    "unsupported",
    "unknown",
]

CapabilityName = Literal[
    "natural-language-generation",
    "structured-output",
    "code-generation",
    "code-analysis",
    "long-context",
    "web-research",
    "local-file-read",
    "local-file-write",
    "database-read",
    "database-write",
    "provider-access",
    "local-model-access",
    "model-registry-read",
    "dataset-registry-read",
    "project-read",
    "project-write",
    "workspace-read",
    "workspace-write",
    "user-confirmation",
    "sensitive-data-review",
    "future-tool-use",
    "future-agent-use",
]

SensitivityCategory = Literal[
    "public",
    "internal",
    "personal",
    "confidential",
    "credential-like",
    "regulated-or-high-risk",
    "unknown",
]

ComplexityBand = Literal["simple", "moderate", "complex", "multi-stage", "unknown"]

AmbiguityState = Literal[
    "clear",
    "minor-ambiguity",
    "clarification-recommended",
    "clarification-required",
]

RouteType = Literal[
    "local-model",
    "external-provider",
    "human-clarification",
    "human-confirmation",
    "future-specialist-agent",
    "unsupported",
    "policy-blocked",
]

RoutingDecisionState = Literal[
    "draft",
    "recommended",
    "awaiting-confirmation",
    "approved",
    "rejected",
    "expired",
    "superseded",
]

ConfidenceLevel = Literal["high", "medium", "low", "unknown"]

PolicyEvaluationResult = Literal["passed", "warned", "blocked", "not-applicable"]

MAX_REQUEST_TEXT_LENGTH = 32_000
DEFAULT_DECISION_TTL_SECONDS = 900  # 15 minutes
CLASSIFIER_VERSION = "step44-v1.0"
ROUTER_VERSION = "step44-router-v1.0"


@dataclass(slots=True)
class TaskRequestRecord:
    task_request_id: str
    project_id: str | None
    workspace_id: str | None
    session_id: str | None
    request_origin: RequestOrigin
    request_text: str
    requested_output_kind: RequestedOutputKind
    explicit_provider_preference: str | None
    explicit_local_preference: bool
    allow_external_processing: bool
    status: TaskRequestStatus
    revision: int
    created_at: str
    updated_at: str


@dataclass(slots=True)
class TaskClassificationRecord:
    classification_id: str
    task_request_id: str
    classifier_version: str
    primary_intent: IntentCategory
    intent_subtype: str | None
    complexity_band: ComplexityBand
    ambiguity_state: AmbiguityState
    sensitivity_category: SensitivityCategory
    capability_requirements: list[str]
    confidence: ConfidenceLevel
    warning_codes: list[str]
    created_at: str


@dataclass(slots=True)
class RoutingCandidateRecord:
    routing_candidate_id: str
    routing_decision_id: str
    route_type: RouteType
    target_id: str | None
    target_display_name: str
    eligible: bool
    score: float | None
    score_breakdown: dict[str, float]
    capability_matches: list[str]
    blocking_reasons: list[str]
    warning_codes: list[str]
    privacy_state: str
    cost_state: str
    availability_state: str
    estimated_input_tokens: int
    estimated_output_tokens: int
    created_at: str


@dataclass(slots=True)
class PolicyEvaluationRecord:
    policy_evaluation_id: str
    routing_decision_id: str
    policy_id: str
    policy_version: str
    result: PolicyEvaluationResult
    safe_reason_code: str | None
    created_at: str


@dataclass(slots=True)
class RoutingDecisionRecord:
    routing_decision_id: str
    task_request_id: str
    classification_id: str
    router_version: str
    recommended_route_type: RouteType
    recommended_target_id: str | None
    decision_state: RoutingDecisionState
    summary: str
    primary_reasons: list[str]
    warning_codes: list[str]
    human_action_required: bool
    expires_at: str
    revision: int
    created_at: str
    updated_at: str
    candidates: list[RoutingCandidateRecord] = field(default_factory=list)
    policy_evaluations: list[PolicyEvaluationRecord] = field(default_factory=list)
