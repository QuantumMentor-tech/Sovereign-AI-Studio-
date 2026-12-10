"""
Domain models and constants for Phase 7 Step 43:
API-Key Security, Privacy, Cost, and Usage Controls.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


CredentialState = Literal[
    "missing",
    "configured-persistent",
    "configured-session-only",
    "invalid",
    "revoked",
    "disabled",
]

StorageMode = Literal["os-encrypted", "session-only"]

PrivacyPolicyState = Literal[
    "local-only",
    "ask-before-external",
    "external-allowed",
    "external-blocked",
]

ConsentScope = Literal["once", "this-session", "this-provider"]

BudgetScope = Literal["global", "provider", "model", "daily", "monthly", "per-request"]

CostConfidence = Literal["provider-reported", "calculated", "estimated", "unknown"]

UnknownCostPolicy = Literal["block", "confirm", "allow-with-warning"]

UsageEventStatus = Literal[
    "completed",
    "failed",
    "cancelled",
    "timed-out",
    "blocked-by-policy",
]

ProviderAuditEventType = Literal[
    "credential_saved",
    "credential_replaced",
    "credential_revoked",
    "credential_deleted",
    "credential_activated",
    "credential_lease_expired",
    "provider_enabled",
    "provider_disabled",
    "privacy_consent_granted",
    "privacy_consent_revoked",
    "outbound_scan_blocked",
    "budget_warning",
    "budget_exceeded",
    "emergency_stop_triggered",
    "emergency_stop_cleared",
]

DEFAULT_LEASE_TTL_SECONDS = 900  # 15 minutes
DEFAULT_MAX_CONCURRENT_GLOBAL = 2
DEFAULT_MAX_CONCURRENT_PER_PROVIDER = 1
DEFAULT_MAX_QUEUED_REQUESTS = 20


@dataclass(slots=True)
class CredentialMetadataRecord:
    credential_id: str
    provider_id: str
    display_label: str
    storage_mode: StorageMode
    credential_state: CredentialState
    revision: int
    created_at: str
    updated_at: str
    last_validated_at: str | None = None
    last_used_at: str | None = None
    failure_code: str | None = None


@dataclass(slots=True)
class CredentialLeaseRecord:
    lease_id: str
    credential_id: str
    provider_id: str
    issued_at: str
    expires_at: str
    revoked: bool = False


@dataclass(slots=True)
class PrivacyConsentRecord:
    consent_id: str
    provider_id: str
    session_id: str | None
    scope: ConsentScope
    data_categories: list[str]
    granted_at: str
    expires_at: str | None = None
    revision: int = 1


@dataclass(slots=True)
class SecretFinding:
    finding_type: str
    location: str
    severity: Literal["high", "medium"]
    redacted_hint: str


@dataclass(slots=True)
class PathFinding:
    location: str
    redacted_placeholder: str


@dataclass(slots=True)
class OutboundPayloadPreview:
    provider_id: str
    provider_model_id: str
    system_instruction_included: bool
    message_count: int
    estimated_input_tokens: int
    max_output_tokens: int
    estimated_cost_minor_units: int | None
    currency: str | None
    cost_confidence: CostConfidence
    secret_findings: list[SecretFinding] = field(default_factory=list)
    path_findings: list[PathFinding] = field(default_factory=list)
    blocked_reasons: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    requires_consent: bool = True
    consent_granted: bool = False


@dataclass(slots=True)
class UsageEventRecord:
    usage_event_id: str
    provider_id: str
    provider_model_id: str
    request_kind: str
    session_id: str | None
    request_started_at: str
    request_completed_at: str | None
    status: UsageEventStatus
    input_tokens: int | None = None
    output_tokens: int | None = None
    cached_input_tokens: int | None = None
    reasoning_tokens: int | None = None
    total_tokens: int | None = None
    provider_reported: bool = False
    estimated_cost_minor_units: int | None = None
    currency: str | None = None
    pricing_profile_id: str | None = None
    cost_confidence: CostConfidence = "unknown"
    failure_code: str | None = None


@dataclass(slots=True)
class PricingProfileRecord:
    pricing_profile_id: str
    provider_id: str
    provider_model_pattern: str
    currency: str
    input_cost_per_million_tokens: int
    output_cost_per_million_tokens: int
    cached_input_cost_per_million_tokens: int | None
    reasoning_cost_per_million_tokens: int | None
    effective_from: str
    effective_until: str | None
    source_label: str
    status: Literal["active", "archived"]
    revision: int
    created_at: str
    updated_at: str


@dataclass(slots=True)
class BudgetPolicyRecord:
    budget_policy_id: str
    scope: BudgetScope
    provider_id: str | None
    provider_model_pattern: str | None
    currency: str
    soft_limit_minor_units: int | None
    hard_limit_minor_units: int | None
    warning_threshold_percent: int
    reset_time_zone: str
    unknown_cost_policy: UnknownCostPolicy
    enabled: bool
    revision: int
    created_at: str
    updated_at: str


@dataclass(slots=True)
class BudgetEvaluationResult:
    allowed: bool
    warnings: list[str] = field(default_factory=list)
    blocked_reasons: list[str] = field(default_factory=list)
    requires_unknown_cost_confirmation: bool = False


@dataclass(slots=True)
class PolicyAuditEventRecord:
    audit_id: str
    event_type: str
    provider_id: str | None
    provider_model_id: str | None
    request_id: str | None
    detail_code: str | None
    created_at: str


@dataclass(slots=True)
class ExternalGatewayState:
    state_id: str
    external_providers_enabled: bool
    privacy_policy_state: PrivacyPolicyState
    emergency_stopped: bool
    max_concurrent_global: int
    max_concurrent_per_provider: int
    max_queued_requests: int
    revision: int
    updated_at: str
