"""
Domain models, constants, and bounds for Step 50: Task History, Observability,
and Decision Tracing.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

SPAN_KINDS: frozenset[str] = frozenset({
    "task-request",
    "classification",
    "routing",
    "planning",
    "agent-selection",
    "skill-selection",
    "model-selection",
    "authorization",
    "execution-run",
    "execution-step",
    "execution-attempt",
    "local-runtime",
    "external-provider",
    "deterministic-executor",
    "human-checkpoint",
    "retry",
    "fallback",
    "recovery",
    "rollback",
    "database-operation",
})

SPAN_TERMINAL_STATES: frozenset[str] = frozenset({
    "succeeded",
    "failed",
    "cancelled",
    "timed-out",
    "interrupted",
    "blocked",
    "unknown",
})

EVENT_CATEGORIES: frozenset[str] = frozenset({
    "task",
    "classification",
    "routing",
    "planning",
    "agent",
    "skill",
    "selection",
    "authorization",
    "approval",
    "execution",
    "retry",
    "fallback",
    "checkpoint",
    "recovery",
    "rollback",
    "provider",
    "local-runtime",
    "database",
    "security",
    "privacy",
    "budget",
    "system",
})

EVENT_SEVERITIES: frozenset[str] = frozenset({
    "debug",
    "info",
    "notice",
    "warning",
    "error",
    "critical",
})

DECISION_TRACE_TYPES: frozenset[str] = frozenset({
    "classification",
    "routing",
    "planning-strategy",
    "agent-selection",
    "skill-selection",
    "model-selection",
    "fallback-selection",
    "permission-resolution",
    "approval-gate",
    "authorization",
    "retry",
    "recovery",
    "rollback",
})

FACTOR_RESULTS: frozenset[str] = frozenset({
    "supported",
    "unsupported",
    "passed",
    "warned",
    "blocked",
    "selected",
    "not-selected",
    "not-applicable",
    "unknown",
})

ACTOR_KINDS: frozenset[str] = frozenset({
    "user",
    "backend",
    "electron-main",
    "local-runtime",
    "external-provider",
    "policy-engine",
    "recovery-engine",
    "rollback-engine",
})

METRIC_CONFIDENCES: frozenset[str] = frozenset({
    "measured",
    "runtime-reported",
    "provider-reported",
    "estimated",
    "unknown",
})

MAX_SAFE_SUMMARY_CHARS = 1000
MAX_EVENT_ATTRIBUTES = 50
MAX_ATTRIBUTE_KEY_CHARS = 80
MAX_STRING_ATTRIBUTE_CHARS = 1000
MAX_SERIALIZED_EVENT_BYTES = 64 * 1024  # 64 KiB

MIN_RETENTION_DAYS = 7
MAX_RETENTION_DAYS = 365
DEFAULT_PRUNE_BATCH_SIZE = 500


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class TraceRootRecord:
    trace_id: str
    task_request_id: str
    project_id: str | None
    workspace_id: str | None
    safe_title: str
    intent_category: str | None
    route_type: str | None
    status: str
    first_event_at: str
    last_event_at: str
    event_count: int
    span_count: int
    warning_count: int
    revision: int
    created_at: str
    updated_at: str


@dataclass
class TraceSpanRecord:
    span_id: str
    trace_id: str
    parent_span_id: str | None
    span_kind: str
    entity_kind: str | None
    entity_id: str | None
    state: str
    started_at: str
    completed_at: str | None
    duration_ms: int | None
    failure_code: str | None
    created_at: str


@dataclass
class ObservabilityEventRecord:
    event_id: str
    trace_id: str
    span_id: str | None
    parent_span_id: str | None
    correlation_id: str
    causation_event_id: str | None
    event_category: str
    event_type: str
    severity: str
    entity_kind: str | None
    entity_id: str | None
    safe_summary: str
    safe_attributes_json: str
    occurred_at: str
    recorded_at: str
    sequence_number: int
    schema_version: str = "1.0"


@dataclass
class DecisionFactorRecord:
    factor_id: str
    decision_trace_id: str
    trace_id: str
    factor_category: str
    safe_description: str
    result: str
    weight: float = 1.0
    hard_constraint: bool = False
    evidence_confidence: str = "measured"


@dataclass
class DecisionTraceRecord:
    decision_trace_id: str
    trace_id: str
    decision_type: str
    decision_entity_id: str
    policy_versions_json: str
    decision_result: str
    safe_summary: str
    human_action_required: bool
    superseded: bool
    expired: bool
    created_at: str
    factors: list[DecisionFactorRecord] = field(default_factory=list)


@dataclass
class StateTransitionRecord:
    transition_id: str
    trace_id: str
    entity_kind: str
    entity_id: str
    from_state: str
    to_state: str
    transition_reason_code: str
    actor_kind: str
    occurred_at: str
    sequence_number: int


@dataclass
class PerformanceMetricRecord:
    performance_metric_id: str
    trace_id: str | None
    span_id: str | None
    metric_name: str
    metric_value: float | None
    metric_unit: str
    confidence: str
    recorded_at: str
    expires_at: str


@dataclass
class SecurityAuditEventRecord:
    audit_event_id: str
    trace_id: str | None
    action_kind: str
    actor_kind: str
    entity_kind: str
    entity_id: str
    outcome: str
    safe_reason_code: str
    occurred_at: str
    recorded_at: str


@dataclass
class RetentionPolicyRecord:
    policy_id: str
    task_history_days: int
    security_audit_days: int
    performance_metrics_days: int
    completed_events_days: int
    failed_events_days: int
    updated_at: str


@dataclass
class RetentionRunRecord:
    retention_run_id: str
    status: str
    deleted_trace_count: int
    deleted_event_count: int
    deleted_metric_count: int
    preserved_active_count: int
    started_at: str
    completed_at: str | None


@dataclass
class DiagnosticExportRecord:
    export_id: str
    format_version: str
    file_extension: str
    included_sections_json: str
    manifest_sha256: str
    record_count: int
    created_at: str
