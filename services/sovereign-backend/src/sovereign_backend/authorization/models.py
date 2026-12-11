"""
Domain models and vocabularies for Phase 8 Step 48:
Permission and Human-Approval Gates.
Deny-by-default authorization boundary before Step 49 execution.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

SubjectKind = Literal["agent-skill-binding", "deterministic-executor", "human"]

ResourceKind = Literal[
    "project",
    "workspace",
    "session",
    "model",
    "model-profile",
    "provider",
    "provider-model",
    "registry-record",
    "plan",
    "plan-step",
    "generated-output",
    "future-artifact",
]

PermissionAvailability = Literal["available", "unavailable", "future", "blocked"]

AuthorizationDecisionType = Literal[
    "allowed",
    "allowed-with-conditions",
    "denied",
    "awaiting-human-approval",
    "expired",
    "revoked",
    "invalid",
]

ApprovalGateKind = Literal[
    "external-data-transfer",
    "external-cost",
    "persistent-change",
    "send-communication",
    "publish-content",
    "high-risk-output",
    "fallback-route",
    "sensitive-data-use",
    "destructive-action",
    "credential-change",
    "security-setting-change",
]

ApprovalScope = Literal["one-action", "one-plan-step", "one-execution-run", "one-session-request"]

ApprovalState = Literal[
    "pending",
    "approved",
    "approved-with-conditions",
    "denied",
    "expired",
    "revoked",
    "superseded",
    "invalid",
]

GrantStatus = Literal["active", "consumed", "expired", "revoked", "invalid"]

PERMISSION_REGISTRY_VERSION = "1.0.0"
APPROVAL_POLICY_VERSION = "1.0.0"
RISK_POLICY_VERSION = "1.0.0"
PROVIDER_POLICY_VERSION = "1.0.0"


@dataclass(slots=True)
class AuthorizationSubject:
    subject_kind: SubjectKind
    agent_id: str
    agent_version: str
    skill_id: str
    skill_version: str
    plan_id: str
    plan_revision: int
    plan_step_id: str
    selection_decision_id: str


@dataclass(slots=True)
class ResourceScope:
    resource_kind: ResourceKind
    resource_id: str
    ownership_constraint: str
    access_boundary: str


@dataclass(slots=True)
class PermissionResolutionResult:
    required_permissions: list[str]
    optional_permissions: list[str]
    unavailable_permissions: list[str]
    blocked_permissions: list[str]
    resource_scopes: list[ResourceScope]
    human_approval_requirements: list[ApprovalGateKind]


@dataclass(slots=True)
class ApprovalRequestRecord:
    approval_request_id: str
    plan_id: str
    plan_revision: int
    plan_step_id: str
    selection_decision_id: str
    agent_id: str
    agent_version: str
    skill_id: str
    skill_version: str
    gate_kind: ApprovalGateKind
    risk_level: str
    approval_scope: ApprovalScope
    status: ApprovalState
    safe_action_summary: str
    data_categories: list[str]
    target_summary: str
    cost_summary: str
    permission_summary: str
    conditions: dict[str, object]
    expires_at: str
    revision: int
    created_at: str
    updated_at: str


@dataclass(slots=True)
class AuthorizationGrantRecord:
    authorization_grant_id: str
    approval_request_ids: list[str]
    subject: AuthorizationSubject
    permissions: list[str]
    resource_scopes: list[ResourceScope]
    conditions: dict[str, object]
    policy_version_id: str
    status: GrantStatus
    single_use: bool
    issued_at: str
    expires_at: str
    consumed_at: str | None = None
    revision: int = 1


@dataclass(slots=True)
class AuthorizationDecisionRecord:
    decision: AuthorizationDecisionType
    safe_summary: str
    required_permissions: list[str]
    granted_permissions: list[str]
    denied_permissions: list[str]
    conditions: dict[str, object]
    human_action_required: bool
    expires_at: str | None
    approval_requests: list[ApprovalRequestRecord] = field(default_factory=list)
    grant: AuthorizationGrantRecord | None = None
