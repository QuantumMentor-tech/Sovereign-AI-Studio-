"""
Data models and contracts for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class CodingTaskType(str, Enum):
    EXPLAIN = "explain"
    INVESTIGATE = "investigate"
    FIX_BUG = "fix-bug"
    ADD_FEATURE = "add-feature"
    REFACTOR_BOUNDED = "refactor-bounded"
    ADD_TESTS = "add-tests"
    IMPROVE_ACCESSIBILITY = "improve-accessibility"
    IMPROVE_PERFORMANCE_BOUNDED = "improve-performance-bounded"
    IMPROVE_SECURITY_BOUNDED = "improve-security-bounded"
    UPDATE_DOCUMENTATION = "update-documentation"
    PREPARE_MIGRATION = "prepare-migration"
    REVIEW_DIFF = "review-diff"
    REVIEW_ARCHITECTURE = "review-architecture"
    REVIEW_UI_REGRESSION = "review-ui-regression"
    PREPARE_RELEASE_NOTES = "prepare-release-notes"


class CodingRiskCategory(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class CodingTaskState(str, Enum):
    DRAFT = "draft"
    AWAITING_PLAN_APPROVAL = "awaiting-plan-approval"
    ANALYZING = "analyzing"
    PROPOSING_CHANGES = "proposing-changes"
    AWAITING_CHANGE_APPROVAL = "awaiting-change-approval"
    TESTING = "testing"
    REVIEWING = "reviewing"
    COMPLETED = "completed"
    COMPLETED_WITH_WARNINGS = "completed-with-warnings"
    CANCELLED = "cancelled"
    FAILED = "failed"
    BLOCKED = "blocked"


class CodingChangeOperation(str, Enum):
    MODIFY = "modify"
    CREATE = "create"
    MOVE = "move"
    QUARANTINE = "quarantine"


class CodingChangeStatus(str, Enum):
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    APPLIED = "applied"


class CodingAgentSettings(BaseModel):
    settings_id: str = "default"
    enabled: bool = False
    prefer_local_models: bool = True
    allow_external_with_approval: bool = False
    max_files_to_modify: int = 20
    max_files_to_create: int = 20
    max_files_to_quarantine: int = 5
    max_total_diff_lines: int = 2000
    max_execution_minutes: int = 30
    max_test_minutes: int = 30
    max_repair_cycles: int = 2
    require_independent_review_high: bool = True
    updated_at: str = ""


class CodingAgentSettingsUpdate(BaseModel):
    enabled: bool | None = None
    prefer_local_models: bool | None = None
    allow_external_with_approval: bool | None = None
    max_files_to_modify: int | None = Field(default=None, ge=1, le=100)
    max_files_to_create: int | None = Field(default=None, ge=1, le=100)
    max_files_to_quarantine: int | None = Field(default=None, ge=0, le=20)
    max_total_diff_lines: int | None = Field(default=None, ge=10, le=10000)
    max_execution_minutes: int | None = Field(default=None, ge=1, le=120)
    max_test_minutes: int | None = Field(default=None, ge=1, le=120)
    max_repair_cycles: int | None = Field(default=None, ge=0, le=5)
    require_independent_review_high: bool | None = None


class RepositoryBindingInput(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    workspace_id: str = Field(..., min_length=1, max_length=128)
    workspace_root_id: str = Field(..., min_length=1, max_length=128)
    repository_id: str = Field(..., min_length=1, max_length=128)
    repository_head: str = Field(..., min_length=4, max_length=64)
    repository_branch: str = Field(..., min_length=1, max_length=128)
    repository_status_revision: str = Field(..., min_length=1, max_length=128)
    detached_head: bool = False
    conflicted: bool = False
    in_progress_op: str | None = None
    is_forgemind: bool = False


class CodingChangeProposalInput(BaseModel):
    relative_path: str = Field(..., min_length=1, max_length=400)
    operation: CodingChangeOperation
    current_revision: str = "rev-0"
    proposed_revision: str = "rev-1"
    diff_text: str = Field(..., min_length=1, max_length=50000)
    reason: str = Field(..., min_length=1, max_length=1000)
    risk_category: CodingRiskCategory = CodingRiskCategory.MODERATE
    related_tests: list[str] = Field(default_factory=list)


class CreateCodingTaskRequest(BaseModel):
    task_type: CodingTaskType
    objective: str = Field(..., min_length=3, max_length=4000)
    binding: RepositoryBindingInput
    files_to_read: list[str] = Field(default_factory=list)
    files_to_modify: list[str] = Field(default_factory=list)
    files_to_create: list[str] = Field(default_factory=list)
    files_to_quarantine: list[str] = Field(default_factory=list)
    proposed_changes: list[CodingChangeProposalInput] = Field(default_factory=list)


class CodingPlanRevision(BaseModel):
    revision_id: str
    plan_id: str
    task_id: str
    revision_number: int
    objective: str
    assumptions: list[str] = Field(default_factory=list)
    affected_components: list[str] = Field(default_factory=list)
    files_to_read: list[str] = Field(default_factory=list)
    files_to_modify: list[str] = Field(default_factory=list)
    files_to_create: list[str] = Field(default_factory=list)
    files_to_quarantine: list[str] = Field(default_factory=list)
    architecture_impact: str = ""
    data_impact: str = ""
    security_impact: str = ""
    ui_impact: str = ""
    dependency_impact: str = ""
    tests: list[str] = Field(default_factory=list)
    rollback_plan: str = ""
    stop_conditions: list[str] = Field(default_factory=list)
    cited_instructions: list[str] = Field(default_factory=list)
    created_at: str = ""


class CodingPlanRecord(BaseModel):
    plan_id: str
    task_id: str
    current_revision: int
    status: str
    decision_reason: str | None = None
    decided_at: str | None = None
    revision: CodingPlanRevision
    created_at: str = ""
    updated_at: str = ""


class CodingPlanUpdateRequest(BaseModel):
    objective: str | None = Field(default=None, min_length=3, max_length=4000)
    assumptions: list[str] | None = None
    files_to_modify: list[str] | None = None
    files_to_create: list[str] | None = None
    files_to_quarantine: list[str] | None = None
    tests: list[str] | None = None
    rollback_plan: str | None = None
    expected_revision: int | None = None


class CodingPlanDecisionRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=500)
    expected_revision: int | None = None


class CodingChangeItem(BaseModel):
    change_id: str
    change_set_id: str
    task_id: str
    relative_path: str
    operation: CodingChangeOperation
    current_revision: str
    proposed_revision: str
    diff_text: str
    diff_lines: int
    reason: str
    risk_category: CodingRiskCategory
    related_tests: list[str] = Field(default_factory=list)
    step52_proposal_id: str | None = None
    status: CodingChangeStatus = CodingChangeStatus.PENDING_APPROVAL
    decision_reason: str | None = None
    decided_at: str | None = None
    applied_at: str | None = None
    created_at: str = ""


class CodingChangeDecisionRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=500)
    expected_revision: str | None = None


class CodingTestRunRecord(BaseModel):
    test_run_id: str
    task_id: str
    test_plan_id: str | None = None
    command_profile: str
    sandbox_backend: str
    test_type: str
    state: str
    duration_ms: int = 0
    passed_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    pre_existing_failures: int = 0
    introduced_failures: int = 0
    output_truncated: bool = False
    cleanup_state: str = "cleaned"
    retry_count: int = 0
    summary: str = ""
    created_at: str = ""


class RunCodingTestsRequest(BaseModel):
    command_profile: str = "pytest-focused"
    test_type: str = "unit"
    simulate_failure: bool = False


class CodingReviewRecord(BaseModel):
    review_id: str
    task_id: str
    review_kind: str
    checklist: dict[str, Any] = Field(default_factory=dict)
    uncertainty_notes: list[str] = Field(default_factory=list)
    independent_package: dict[str, Any] | None = None
    self_approved: bool = False
    created_at: str = ""


class CodingCompletionReport(BaseModel):
    report_id: str
    task_id: str
    summary: str
    changed_files: list[str] = Field(default_factory=list)
    test_run_ids: list[str] = Field(default_factory=list)
    git_proposals: list[dict[str, Any]] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    rollback_note: str = ""
    state: CodingTaskState
    created_at: str = ""


class CodingTaskRecord(BaseModel):
    task_id: str
    project_id: str
    workspace_id: str
    workspace_root_id: str
    repository_id: str
    task_type: CodingTaskType
    risk_category: CodingRiskCategory
    objective: str
    state: CodingTaskState
    baseline: dict[str, Any] = Field(default_factory=dict)
    instructions: list[str] = Field(default_factory=list)
    architecture: dict[str, Any] = Field(default_factory=dict)
    change_budget: dict[str, Any] = Field(default_factory=dict)
    active_plan_id: str | None = None
    active_change_set_id: str | None = None
    retry_count: int = 0
    warnings: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    rollback_note: str = ""
    created_at: str = ""
    updated_at: str = ""
