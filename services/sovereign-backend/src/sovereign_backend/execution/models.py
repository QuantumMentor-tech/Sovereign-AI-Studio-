"""
Domain models, limits, and constants for Step 49: Execution, Retry, Recovery, and Rollback.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

ExecutionRunState = Literal[
    "queued",
    "validating",
    "running",
    "paused-for-human",
    "cancelling",
    "cancelled",
    "completed",
    "failed",
    "interrupted",
    "rolled-back",
]

ExecutionStepState = Literal[
    "pending",
    "ready",
    "running",
    "retrying",
    "falling-back",
    "waiting-human",
    "completed",
    "failed",
    "cancelled",
    "skipped",
    "rolled-back",
]

ExecutionResultState = Literal[
    "succeeded",
    "failed",
    "cancelled",
    "interrupted",
    "outcome-unknown",
    "rolled-back",
]

ExecutionKind = Literal[
    "local-model",
    "external-provider",
    "deterministic",
    "human-checkpoint",
    "tool",
]

FailureCategory = Literal[
    "transient-runtime",
    "transient-provider",
    "timeout",
    "rate-limited",
    "validation-error",
    "policy-denied",
    "authorization-invalid",
    "unsupported-kind",
    "cancelled",
    "internal-error",
]

SUPPORTED_EXECUTION_KINDS: frozenset[str] = frozenset({
    "local-model",
    "external-provider",
    "deterministic",
    "human-checkpoint",
    "tool",
})

UNSUPPORTED_EXECUTION_KINDS: frozenset[str] = frozenset({
    "file-read",
    "file-write",
    "file-delete",
    "shell",
    "terminal",
    "web-research",
    "network-tool",
    "email-send",
    "content-publish",
    "deployment",
    "system-modification",
    "credential-modification",
    "agent-delegation",
    "parallel-agent",
    "dynamic-plugin",
})

MAX_ATTEMPTS_PER_TARGET = 2
MAX_RETRIES_PER_STEP = 2
MAX_RETRIES_PER_RUN = 5
MAX_FALLBACK_TRANSITIONS_PER_STEP = 3
RETRY_BACKOFF_MS: tuple[int, ...] = (500, 2000)

MAX_OUTPUT_BYTES = 512 * 1024  # 512 KiB per step output
MAX_OUTPUTS_PER_RUN = 50
MAX_TOTAL_OUTPUT_BYTES_PER_RUN = 4 * 1024 * 1024  # 4 MiB total per run


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class StepExecutionBinding:
    plan_step_id: str
    selection_decision_id: str
    authorization_grant_id: str
    execution_kind: str
    input_overrides: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ExecutionStartRequest:
    plan_id: str
    step_bindings: list[StepExecutionBinding]
    requested_by: str = "user"
    dry_run: bool = False


@dataclass
class ExecutionRunRecord:
    execution_run_id: str
    plan_id: str
    plan_revision: int
    state: str
    total_steps: int
    completed_steps: int
    total_retries: int
    max_retries_per_run: int
    total_output_bytes: int
    current_step_id: str | None
    error_code: str | None
    error_message: str | None
    interrupted_reason: str | None
    outcome_unknown_warning: bool
    created_at: str
    started_at: str | None
    completed_at: str | None
    updated_at: str


@dataclass
class ExecutionRunStepRecord:
    execution_step_id: str
    execution_run_id: str
    plan_step_id: str
    step_order: int
    execution_kind: str
    agent_id: str
    skill_id: str
    selection_decision_id: str
    authorization_grant_id: str
    state: str
    result_state: str | None
    current_target_kind: str | None
    current_target_id: str | None
    attempt_count: int
    retry_count: int
    fallback_count: int
    active_output_id: str | None
    error_code: str | None
    error_message: str | None
    started_at: str | None
    completed_at: str | None
    updated_at: str


@dataclass
class ExecutionAttemptRecord:
    attempt_id: str
    execution_run_id: str
    execution_step_id: str
    attempt_number: int
    target_kind: str
    target_id: str
    provider_id: str | None
    model_id: str | None
    status: str
    failure_category: str | None
    retryable: bool
    duration_ms: int
    error_code: str | None
    error_message: str | None
    started_at: str
    completed_at: str | None


@dataclass
class ExecutionStepOutputRecord:
    output_id: str
    execution_run_id: str
    execution_step_id: str
    plan_step_id: str
    output_index: int
    content_type: str
    content_text: str
    byte_size: int
    content_sha256: str
    is_active: bool
    superseded_by_output_id: str | None
    rolled_back: bool
    created_at: str


@dataclass
class ExecutionHumanCheckpointRecord:
    checkpoint_id: str
    execution_run_id: str
    execution_step_id: str
    plan_step_id: str
    status: str  # pending | approved | rejected | revision-requested
    prompt_summary: str
    decision_note: str | None
    decided_by: str | None
    created_at: str
    decided_at: str | None


@dataclass
class ExecutionRecoveryCheckpointRecord:
    recovery_checkpoint_id: str
    execution_run_id: str
    last_completed_step_id: str | None
    next_plan_step_id: str | None
    run_state_snapshot_json: str
    step_states_json: str
    outcome_unknown_flag: bool
    created_at: str


@dataclass
class ExecutionRetryDecisionRecord:
    retry_decision_id: str
    execution_run_id: str
    execution_step_id: str
    attempt_number: int
    failure_category: str
    should_retry: bool
    backoff_ms: int
    reason: str
    created_at: str


@dataclass
class ExecutionFallbackTransitionRecord:
    transition_id: str
    execution_run_id: str
    execution_step_id: str
    from_target_kind: str
    from_target_id: str
    to_target_kind: str
    to_target_id: str
    reason: str
    approved: bool
    created_at: str


@dataclass
class ExecutionRollbackRecord:
    rollback_id: str
    execution_run_id: str
    scope: str  # full-run | from-step
    target_step_id: str | None
    reason: str
    status: str  # completed | failed
    superseded_output_count: int
    created_at: str
    completed_at: str | None


@dataclass
class ExecutionRollbackActionRecord:
    action_id: str
    rollback_id: str
    execution_run_id: str
    action_kind: str
    target_id: str
    status: str
    detail: str
    created_at: str


@dataclass(frozen=True)
class ExecutorResult:
    ok: bool
    output_text: str = ""
    content_type: str = "text/plain"
    failure_category: str | None = None
    error_code: str | None = None
    error_message: str | None = None
    duration_ms: int = 0
    provider_id: str | None = None
    model_id: str | None = None
