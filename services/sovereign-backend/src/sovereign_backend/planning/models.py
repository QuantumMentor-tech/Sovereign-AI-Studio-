"""
Domain models and vocabularies for Phase 8 Step 45:
Planning and Task-Decomposition Engine.
No execution states (`running`, `completed`, `failed`, `cancelled`) exist here.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

PlanState = Literal[
    "draft",
    "validating",
    "ready-for-review",
    "awaiting-approval",
    "approved",
    "rejected",
    "expired",
    "superseded",
    "invalid",
]

PlanStepState = Literal[
    "proposed",
    "needs-review",
    "blocked",
    "approved",
    "removed",
]

StepKind = Literal[
    "analysis",
    "information-gathering",
    "content-generation",
    "content-editing",
    "code-generation",
    "code-review",
    "data-transformation",
    "decision",
    "human-review",
    "configuration",
    "validation",
    "future-tool-operation",
    "future-agent-operation",
]

RiskLevel = Literal["low", "moderate", "high", "critical", "unknown"]

EstimatedEffort = Literal["small", "medium", "large", "unknown"]

PlanningStrategy = Literal["deterministic-template", "local-model-assisted", "manual"]

InputBindingKind = Literal[
    "task-request",
    "prior-step-output",
    "user-provided",
    "project-context",
    "workspace-context",
    "session-context",
    "registry-reference",
    "future-runtime-reference",
]

OutputKind = Literal[
    "text",
    "structured-data",
    "code",
    "document",
    "decision",
    "validation-result",
    "configuration-proposal",
    "research-notes",
    "future-artifact",
]

ValidationCategory = Literal[
    "structure",
    "dependencies",
    "capabilities",
    "routing",
    "privacy",
    "cost",
    "risk",
    "human-approval",
    "ownership",
    "limits",
]

ValidationResultStatus = Literal["valid", "valid-with-warnings", "invalid", "blocked"]

MAX_PLAN_STEPS = 50
MAX_DEPENDENCY_EDGES = 200
MAX_DEPENDENCY_DEPTH = 20
MAX_PLAN_TITLE_LENGTH = 160
MAX_PLAN_SUMMARY_LENGTH = 4_000
DEFAULT_PLAN_TTL_HOURS = 24


@dataclass(slots=True)
class StepInputBinding:
    plan_step_input_id: str
    plan_step_id: str
    input_key: str
    input_kind: InputBindingKind
    source_reference: str
    required: bool = True
    description: str = ""


@dataclass(slots=True)
class StepExpectedOutput:
    plan_step_output_id: str
    plan_step_id: str
    output_key: str
    output_kind: OutputKind
    required: bool = True
    description: str = ""
    maximum_size_hint: str = "medium"


@dataclass(slots=True)
class PlanStepRecord:
    plan_step_id: str
    plan_id: str
    sequence_hint: int
    title: str
    description: str
    step_kind: StepKind
    required_capabilities: list[str]
    preferred_route_type: str | None
    preferred_target_id: str | None
    input_bindings: list[StepInputBinding]
    expected_outputs: list[StepExpectedOutput]
    dependencies: list[str]  # predecessor plan_step_ids
    risk_level: RiskLevel
    requires_human_confirmation: bool
    requires_human_review: bool
    estimated_effort: EstimatedEffort
    state: PlanStepState
    revision: int
    created_at: str
    updated_at: str


@dataclass(slots=True)
class PlanDependencyRecord:
    dependency_id: str
    plan_id: str
    predecessor_step_id: str
    successor_step_id: str
    created_at: str


@dataclass(slots=True)
class PlanValidationFinding:
    validation_id: str
    plan_id: str
    category: ValidationCategory
    result: ValidationResultStatus
    step_id: str | None
    message: str
    created_at: str


@dataclass(slots=True)
class PlanSimulationReport:
    plan_id: str
    ordered_step_ids: list[str]
    unavailable_routes: list[str]
    missing_capabilities: list[str]
    blocked_step_ids: list[str]
    human_checkpoint_step_ids: list[str]
    warnings: list[str]
    ready_for_approval: bool


@dataclass(slots=True)
class ExecutionPlanRecord:
    plan_id: str
    task_request_id: str
    routing_decision_id: str | None
    plan_version: int
    title: str
    summary: str
    state: PlanState
    planning_strategy: PlanningStrategy
    complexity: str
    risk_level: RiskLevel
    estimated_step_count: int
    human_checkpoint_count: int
    supersedes_plan_id: str | None
    revision: int
    created_at: str
    updated_at: str
    expires_at: str
    steps: list[PlanStepRecord] = field(default_factory=list)
    dependencies: list[PlanDependencyRecord] = field(default_factory=list)
    validations: list[PlanValidationFinding] = field(default_factory=list)
