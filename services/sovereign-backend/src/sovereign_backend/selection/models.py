"""
Domain models and vocabularies for Phase 8 Step 47:
Model Selection, Confidence, and Fallback Routing.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

ExecutionTargetKind = Literal[
    "local-model-profile",
    "external-provider-model",
    "deterministic-executor",
    "human-only",
    "unavailable",
]

CapabilityMatchState = Literal["matched", "partially-matched", "not-matched", "unknown"]
ContextFitState = Literal["fits", "fits-with-warning", "does-not-fit", "unknown"]
ResourceFitState = Literal["safe", "warning", "blocked", "unknown"]
ProviderFitState = Literal["ready", "ready-with-warning", "temporarily-unavailable", "blocked", "unknown"]
PrivacyFitState = Literal["local", "external-approved", "external-review-required", "external-blocked", "unknown"]
CostFitState = Literal["within-budget", "soft-limit-warning", "hard-limit-blocked", "cost-unknown", "not-applicable"]
EvidenceConfidence = Literal["verified", "measured", "reported", "estimated", "inferred", "unknown"]
SelectionConfidence = Literal["high", "medium", "low", "unknown"]

SelectionDecisionState = Literal[
    "draft",
    "evaluating",
    "recommended",
    "awaiting-permission-review",
    "approved-for-gating",
    "rejected",
    "expired",
    "superseded",
    "invalid",
]

APPROVED_FALLBACK_TRIGGERS: tuple[str, ...] = (
    "target-unavailable",
    "runtime-start-failed",
    "provider-unavailable",
    "rate-limited-before-output",
    "timeout-before-output",
    "context-limit-discovered-before-output",
    "resource-guard-blocked-before-output",
    "model-source-missing",
    "credential-invalid-before-output",
)

NON_FALLBACK_FAILURES: tuple[str, ...] = (
    "content-policy-block",
    "secret-scan-block",
    "path-policy-block",
    "budget-hard-limit",
    "permission-denied",
    "human-approval-denied",
    "partial-output-produced",
    "completed-output-invalid",
    "external-emergency-stop",
    "critical-risk-block",
    "user-cancelled",
)

MAX_FALLBACK_TARGETS = 4
DEFAULT_SELECTION_TTL_SECONDS = 900  # 15 minutes
SCORING_POLICY_ID = "sovereign.selection.policy"
SCORING_POLICY_VERSION = "1.0.0"


@dataclass(slots=True)
class ModelSelectionRequestRecord:
    selection_request_id: str
    task_request_id: str
    routing_decision_id: str | None
    plan_id: str
    plan_revision: int
    plan_step_id: str
    agent_id: str
    agent_version: str
    skill_id: str
    skill_version: str
    required_capabilities: list[str]
    required_input_tokens: int
    requested_output_tokens: int
    required_output_kind: str
    sensitivity_category: str
    local_only: bool
    external_allowed: bool
    revision: int
    created_at: str


@dataclass(slots=True)
class SelectionCandidateRecord:
    candidate_id: str
    selection_decision_id: str
    execution_target_kind: ExecutionTargetKind
    execution_target_id: str
    runtime_or_provider_id: str | None
    model_id: str | None
    profile_id: str | None
    eligible: bool
    score: float
    capability_match: CapabilityMatchState
    context_fit: ContextFitState
    resource_fit: ResourceFitState
    provider_fit: ProviderFitState
    privacy_fit: PrivacyFitState
    cost_fit: CostFitState
    confidence: SelectionConfidence
    blocking_reasons: list[str]
    warning_codes: list[str]
    score_breakdown: dict[str, float]
    created_at: str
    display_name: str = ""


@dataclass(slots=True)
class ConfidenceEvidenceRecord:
    evidence_id: str
    selection_decision_id: str
    candidate_id: str | None
    evidence_type: str
    evidence_source: str
    confidence: EvidenceConfidence
    observed_value: str
    safe_summary: str
    observed_at: str
    expires_at: str


@dataclass(slots=True)
class FallbackRouteTargetRecord:
    fallback_target_id: str
    fallback_route_id: str
    position: int
    candidate_id: str
    execution_target_kind: ExecutionTargetKind
    execution_target_id: str
    target_display_name: str
    confidence: SelectionConfidence
    triggers: list[str]
    requires_step48_approval: bool
    privacy_implication: str
    cost_implication: str


@dataclass(slots=True)
class FallbackRouteRecord:
    fallback_route_id: str
    selection_decision_id: str
    route_confidence: SelectionConfidence
    route_coverage: str
    target_count: int
    uncovered_conditions: list[str]
    status: str
    revision: int
    created_at: str
    updated_at: str
    targets: list[FallbackRouteTargetRecord] = field(default_factory=list)


@dataclass(slots=True)
class ModelSelectionDecisionRecord:
    selection_decision_id: str
    selection_request_id: str
    scoring_policy_id: str
    scoring_policy_version: str
    primary_candidate_id: str | None
    selection_confidence: SelectionConfidence
    decision_state: SelectionDecisionState
    safe_summary: str
    warning_codes: list[str]
    expires_at: str
    revision: int
    created_at: str
    updated_at: str
    candidates: list[SelectionCandidateRecord] = field(default_factory=list)
    evidence: list[ConfidenceEvidenceRecord] = field(default_factory=list)
    fallback_route: FallbackRouteRecord | None = None
