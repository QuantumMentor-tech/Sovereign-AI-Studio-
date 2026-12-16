"""
SQLite repository for Step 65: Sovereign Coding Agent.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.agents.coding_agent.models import (
    CodingAgentSettings,
    CodingChangeItem,
    CodingChangeOperation,
    CodingChangeStatus,
    CodingCompletionReport,
    CodingPlanRecord,
    CodingPlanRevision,
    CodingReviewRecord,
    CodingRiskCategory,
    CodingTaskRecord,
    CodingTaskState,
    CodingTaskType,
    CodingTestRunRecord,
    RepositoryBindingInput,
)
from sovereign_backend.agents.coding_agent.settings import DEFAULT_CODING_AGENT_SETTINGS
from sovereign_backend.database.connection import open_connection


class CodingAgentRepository:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn
            conn.commit()

    def ensure_defaults(
        self,
        policy_version: str,
        excluded_capabilities: list[str],
        risk_matrix: dict[str, Any],
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT settings_id FROM sovereign_coding_agent_settings WHERE settings_id = 'default'"
            ).fetchone()
            if row is None:
                s = DEFAULT_CODING_AGENT_SETTINGS
                conn.execute(
                    """
                    INSERT INTO sovereign_coding_agent_settings (
                        settings_id, enabled, prefer_local_models, allow_external_with_approval,
                        max_files_to_modify, max_files_to_create, max_files_to_quarantine,
                        max_total_diff_lines, max_execution_minutes, max_test_minutes,
                        max_repair_cycles, require_independent_review_high, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        s.settings_id,
                        int(s.enabled),
                        int(s.prefer_local_models),
                        int(s.allow_external_with_approval),
                        s.max_files_to_modify,
                        s.max_files_to_create,
                        s.max_files_to_quarantine,
                        s.max_total_diff_lines,
                        s.max_execution_minutes,
                        s.max_test_minutes,
                        s.max_repair_cycles,
                        int(s.require_independent_review_high),
                        now,
                    ),
                )
            pv = conn.execute(
                "SELECT policy_version_id FROM sovereign_coding_policy_versions WHERE version_tag = ?",
                (policy_version,),
            ).fetchone()
            if pv is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_coding_policy_versions (
                        policy_version_id, version_tag, excluded_capabilities_json,
                        risk_matrix_json, created_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        f"cpv-{policy_version}",
                        policy_version,
                        json.dumps(excluded_capabilities),
                        json.dumps(risk_matrix),
                        now,
                    ),
                )

    def get_settings(self) -> CodingAgentSettings:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_coding_agent_settings WHERE settings_id = 'default'"
            ).fetchone()
        if row is None:
            return DEFAULT_CODING_AGENT_SETTINGS
        return CodingAgentSettings(
            settings_id=row["settings_id"],
            enabled=bool(row["enabled"]),
            prefer_local_models=bool(row["prefer_local_models"]),
            allow_external_with_approval=bool(row["allow_external_with_approval"]),
            max_files_to_modify=int(row["max_files_to_modify"]),
            max_files_to_create=int(row["max_files_to_create"]),
            max_files_to_quarantine=int(row["max_files_to_quarantine"]),
            max_total_diff_lines=int(row["max_total_diff_lines"]),
            max_execution_minutes=int(row["max_execution_minutes"]),
            max_test_minutes=int(row["max_test_minutes"]),
            max_repair_cycles=int(row["max_repair_cycles"]),
            require_independent_review_high=bool(row["require_independent_review_high"]),
            updated_at=row["updated_at"],
        )

    def save_settings(self, s: CodingAgentSettings) -> CodingAgentSettings:
        now = s.updated_at or datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_coding_agent_settings (
                    settings_id, enabled, prefer_local_models, allow_external_with_approval,
                    max_files_to_modify, max_files_to_create, max_files_to_quarantine,
                    max_total_diff_lines, max_execution_minutes, max_test_minutes,
                    max_repair_cycles, require_independent_review_high, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(settings_id) DO UPDATE SET
                    enabled=excluded.enabled,
                    prefer_local_models=excluded.prefer_local_models,
                    allow_external_with_approval=excluded.allow_external_with_approval,
                    max_files_to_modify=excluded.max_files_to_modify,
                    max_files_to_create=excluded.max_files_to_create,
                    max_files_to_quarantine=excluded.max_files_to_quarantine,
                    max_total_diff_lines=excluded.max_total_diff_lines,
                    max_execution_minutes=excluded.max_execution_minutes,
                    max_test_minutes=excluded.max_test_minutes,
                    max_repair_cycles=excluded.max_repair_cycles,
                    require_independent_review_high=excluded.require_independent_review_high,
                    updated_at=excluded.updated_at
                """,
                (
                    s.settings_id,
                    int(s.enabled),
                    int(s.prefer_local_models),
                    int(s.allow_external_with_approval),
                    s.max_files_to_modify,
                    s.max_files_to_create,
                    s.max_files_to_quarantine,
                    s.max_total_diff_lines,
                    s.max_execution_minutes,
                    s.max_test_minutes,
                    s.max_repair_cycles,
                    int(s.require_independent_review_high),
                    now,
                ),
            )
        return self.get_settings()

    def create_task(
        self,
        *,
        task: CodingTaskRecord,
        binding: RepositoryBindingInput,
        plan: CodingPlanRecord,
        change_set_id: str | None,
        changes: list[CodingChangeItem],
        test_plan_id: str,
        test_categories: list[str],
        test_profiles: list[str],
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_coding_tasks (
                    task_id, project_id, workspace_id, workspace_root_id, repository_id,
                    task_type, risk_category, objective, state, baseline_json,
                    instructions_json, architecture_json, change_budget_json,
                    active_plan_id, active_change_set_id, retry_count,
                    warnings_json, limitations_json, rollback_note, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task.task_id,
                    task.project_id,
                    task.workspace_id,
                    task.workspace_root_id,
                    task.repository_id,
                    task.task_type.value,
                    task.risk_category.value,
                    task.objective,
                    task.state.value,
                    json.dumps(task.baseline),
                    json.dumps(task.instructions),
                    json.dumps(task.architecture),
                    json.dumps(task.change_budget),
                    task.active_plan_id,
                    task.active_change_set_id,
                    task.retry_count,
                    json.dumps(task.warnings),
                    json.dumps(task.limitations),
                    task.rollback_note,
                    task.created_at,
                    task.updated_at,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_coding_repository_bindings (
                    binding_id, task_id, project_id, workspace_id, workspace_root_id,
                    repository_id, repository_head, repository_branch,
                    repository_status_revision, detached_head, conflicted,
                    in_progress_op, validated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"cbind-{task.task_id}",
                    task.task_id,
                    binding.project_id,
                    binding.workspace_id,
                    binding.workspace_root_id,
                    binding.repository_id,
                    binding.repository_head,
                    binding.repository_branch,
                    binding.repository_status_revision,
                    int(binding.detached_head),
                    int(binding.conflicted),
                    binding.in_progress_op,
                    task.created_at,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_coding_plans (
                    plan_id, task_id, current_revision, status, decision_reason,
                    decided_at, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    plan.plan_id,
                    plan.task_id,
                    plan.current_revision,
                    plan.status,
                    plan.decision_reason,
                    plan.decided_at,
                    plan.created_at,
                    plan.updated_at,
                ),
            )
            self._insert_plan_revision(conn, plan.revision)
            if change_set_id:
                total_lines = sum(c.diff_lines for c in changes)
                conn.execute(
                    """
                    INSERT INTO sovereign_coding_change_sets (
                        change_set_id, task_id, plan_id, plan_revision, status,
                        total_diff_lines, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        change_set_id,
                        task.task_id,
                        plan.plan_id,
                        plan.current_revision,
                        "awaiting-change-approval",
                        total_lines,
                        task.created_at,
                        task.updated_at,
                    ),
                )
                for c in changes:
                    conn.execute(
                        """
                        INSERT INTO sovereign_coding_change_items (
                            change_id, change_set_id, task_id, relative_path, operation,
                            current_revision, proposed_revision, diff_text, diff_lines,
                            reason, risk_category, related_tests_json, step52_proposal_id,
                            status, decision_reason, decided_at, applied_at, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            c.change_id,
                            c.change_set_id,
                            c.task_id,
                            c.relative_path,
                            c.operation.value,
                            c.current_revision,
                            c.proposed_revision,
                            c.diff_text,
                            c.diff_lines,
                            c.reason,
                            c.risk_category.value,
                            json.dumps(c.related_tests),
                            c.step52_proposal_id,
                            c.status.value,
                            c.decision_reason,
                            c.decided_at,
                            c.applied_at,
                            c.created_at,
                        ),
                    )
            conn.execute(
                """
                INSERT INTO sovereign_coding_test_plans (
                    test_plan_id, task_id, categories_json, command_profiles_json, created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    test_plan_id,
                    task.task_id,
                    json.dumps(test_categories),
                    json.dumps(test_profiles),
                    task.created_at,
                ),
            )

    def _insert_plan_revision(self, conn: sqlite3.Connection, rev: CodingPlanRevision) -> None:
        conn.execute(
            """
            INSERT INTO sovereign_coding_plan_revisions (
                revision_id, plan_id, task_id, revision_number, objective,
                assumptions_json, affected_components_json, files_to_read_json,
                files_to_modify_json, files_to_create_json, files_to_quarantine_json,
                architecture_impact, data_impact, security_impact, ui_impact,
                dependency_impact, tests_json, rollback_plan, stop_conditions_json,
                cited_instructions_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rev.revision_id,
                rev.plan_id,
                rev.task_id,
                rev.revision_number,
                rev.objective,
                json.dumps(rev.assumptions),
                json.dumps(rev.affected_components),
                json.dumps(rev.files_to_read),
                json.dumps(rev.files_to_modify),
                json.dumps(rev.files_to_create),
                json.dumps(rev.files_to_quarantine),
                rev.architecture_impact,
                rev.data_impact,
                rev.security_impact,
                rev.ui_impact,
                rev.dependency_impact,
                json.dumps(rev.tests),
                rev.rollback_plan,
                json.dumps(rev.stop_conditions),
                json.dumps(rev.cited_instructions),
                rev.created_at,
            ),
        )

    def get_task(self, task_id: str) -> CodingTaskRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_coding_tasks WHERE task_id = ?", (task_id,)
            ).fetchone()
        return self._row_to_task(row) if row else None

    def list_tasks(self, project_id: str | None = None, limit: int = 50) -> list[CodingTaskRecord]:
        with self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_coding_tasks WHERE project_id = ? ORDER BY created_at DESC LIMIT ?",
                    (project_id, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_coding_tasks ORDER BY created_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
        return [self._row_to_task(r) for r in rows]

    def update_task_state(self, task_id: str, state: CodingTaskState, retry_count: int | None = None) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            if retry_count is not None:
                conn.execute(
                    "UPDATE sovereign_coding_tasks SET state = ?, retry_count = ?, updated_at = ? WHERE task_id = ?",
                    (state.value, retry_count, now, task_id),
                )
            else:
                conn.execute(
                    "UPDATE sovereign_coding_tasks SET state = ?, updated_at = ? WHERE task_id = ?",
                    (state.value, now, task_id),
                )

    def _row_to_task(self, row: sqlite3.Row) -> CodingTaskRecord:
        return CodingTaskRecord(
            task_id=row["task_id"],
            project_id=row["project_id"],
            workspace_id=row["workspace_id"],
            workspace_root_id=row["workspace_root_id"],
            repository_id=row["repository_id"],
            task_type=CodingTaskType(row["task_type"]),
            risk_category=CodingRiskCategory(row["risk_category"]),
            objective=row["objective"],
            state=CodingTaskState(row["state"]),
            baseline=json.loads(row["baseline_json"] or "{}"),
            instructions=json.loads(row["instructions_json"] or "[]"),
            architecture=json.loads(row["architecture_json"] or "{}"),
            change_budget=json.loads(row["change_budget_json"] or "{}"),
            active_plan_id=row["active_plan_id"],
            active_change_set_id=row["active_change_set_id"],
            retry_count=int(row["retry_count"]),
            warnings=json.loads(row["warnings_json"] or "[]"),
            limitations=json.loads(row["limitations_json"] or "[]"),
            rollback_note=row["rollback_note"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def get_binding(self, task_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_coding_repository_bindings WHERE task_id = ?",
                (task_id,),
            ).fetchone()
        return dict(row) if row else None

    def get_plan(self, task_id: str) -> CodingPlanRecord | None:
        with self._connect() as conn:
            prow = conn.execute(
                "SELECT * FROM sovereign_coding_plans WHERE task_id = ?", (task_id,)
            ).fetchone()
            if prow is None:
                return None
            rrow = conn.execute(
                """
                SELECT * FROM sovereign_coding_plan_revisions
                WHERE plan_id = ? AND revision_number = ?
                """,
                (prow["plan_id"], prow["current_revision"]),
            ).fetchone()
        if rrow is None:
            return None
        rev = CodingPlanRevision(
            revision_id=rrow["revision_id"],
            plan_id=rrow["plan_id"],
            task_id=rrow["task_id"],
            revision_number=int(rrow["revision_number"]),
            objective=rrow["objective"],
            assumptions=json.loads(rrow["assumptions_json"] or "[]"),
            affected_components=json.loads(rrow["affected_components_json"] or "[]"),
            files_to_read=json.loads(rrow["files_to_read_json"] or "[]"),
            files_to_modify=json.loads(rrow["files_to_modify_json"] or "[]"),
            files_to_create=json.loads(rrow["files_to_create_json"] or "[]"),
            files_to_quarantine=json.loads(rrow["files_to_quarantine_json"] or "[]"),
            architecture_impact=rrow["architecture_impact"],
            data_impact=rrow["data_impact"],
            security_impact=rrow["security_impact"],
            ui_impact=rrow["ui_impact"],
            dependency_impact=rrow["dependency_impact"],
            tests=json.loads(rrow["tests_json"] or "[]"),
            rollback_plan=rrow["rollback_plan"],
            stop_conditions=json.loads(rrow["stop_conditions_json"] or "[]"),
            cited_instructions=json.loads(rrow["cited_instructions_json"] or "[]"),
            created_at=rrow["created_at"],
        )
        return CodingPlanRecord(
            plan_id=prow["plan_id"],
            task_id=prow["task_id"],
            current_revision=int(prow["current_revision"]),
            status=prow["status"],
            decision_reason=prow["decision_reason"],
            decided_at=prow["decided_at"],
            revision=rev,
            created_at=prow["created_at"],
            updated_at=prow["updated_at"],
        )

    def add_plan_revision(self, plan_id: str, new_rev: CodingPlanRevision) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            self._insert_plan_revision(conn, new_rev)
            conn.execute(
                """
                UPDATE sovereign_coding_plans
                SET current_revision = ?, status = 'awaiting-plan-approval', updated_at = ?
                WHERE plan_id = ?
                """,
                (new_rev.revision_number, now, plan_id),
            )

    def decide_plan(self, plan_id: str, status: str, reason: str | None) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_coding_plans
                SET status = ?, decision_reason = ?, decided_at = ?, updated_at = ?
                WHERE plan_id = ?
                """,
                (status, reason, now, now, plan_id),
            )

    def list_changes(self, task_id: str) -> list[CodingChangeItem]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_coding_change_items WHERE task_id = ? ORDER BY created_at ASC",
                (task_id,),
            ).fetchall()
        return [self._row_to_change(r) for r in rows]

    def get_change(self, change_id: str) -> CodingChangeItem | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_coding_change_items WHERE change_id = ?",
                (change_id,),
            ).fetchone()
        return self._row_to_change(row) if row else None

    def update_change_status(
        self,
        change_id: str,
        *,
        status: CodingChangeStatus,
        reason: str | None = None,
        decided_at: str | None = None,
        applied_at: str | None = None,
    ) -> CodingChangeItem | None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_coding_change_items
                SET status = ?,
                    decision_reason = COALESCE(?, decision_reason),
                    decided_at = COALESCE(?, decided_at),
                    applied_at = COALESCE(?, applied_at)
                WHERE change_id = ?
                """,
                (status.value, reason, decided_at, applied_at, change_id),
            )
        return self.get_change(change_id)

    def _row_to_change(self, row: sqlite3.Row) -> CodingChangeItem:
        return CodingChangeItem(
            change_id=row["change_id"],
            change_set_id=row["change_set_id"],
            task_id=row["task_id"],
            relative_path=row["relative_path"],
            operation=CodingChangeOperation(row["operation"]),
            current_revision=row["current_revision"],
            proposed_revision=row["proposed_revision"],
            diff_text=row["diff_text"],
            diff_lines=int(row["diff_lines"]),
            reason=row["reason"],
            risk_category=CodingRiskCategory(row["risk_category"]),
            related_tests=json.loads(row["related_tests_json"] or "[]"),
            step52_proposal_id=row["step52_proposal_id"],
            status=CodingChangeStatus(row["status"]),
            decision_reason=row["decision_reason"],
            decided_at=row["decided_at"],
            applied_at=row["applied_at"],
            created_at=row["created_at"],
        )

    def save_test_run(self, run: CodingTestRunRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_coding_test_runs (
                    test_run_id, task_id, test_plan_id, command_profile,
                    sandbox_backend, test_type, state, duration_ms,
                    passed_count, failed_count, skipped_count,
                    pre_existing_failures, introduced_failures, output_truncated,
                    cleanup_state, retry_count, summary, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run.test_run_id,
                    run.task_id,
                    run.test_plan_id,
                    run.command_profile,
                    run.sandbox_backend,
                    run.test_type,
                    run.state,
                    run.duration_ms,
                    run.passed_count,
                    run.failed_count,
                    run.skipped_count,
                    run.pre_existing_failures,
                    run.introduced_failures,
                    int(run.output_truncated),
                    run.cleanup_state,
                    run.retry_count,
                    run.summary,
                    run.created_at,
                ),
            )

    def list_test_runs(self, task_id: str) -> list[CodingTestRunRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_coding_test_runs WHERE task_id = ? ORDER BY created_at ASC",
                (task_id,),
            ).fetchall()
        return [
            CodingTestRunRecord(
                test_run_id=r["test_run_id"],
                task_id=r["task_id"],
                test_plan_id=r["test_plan_id"],
                command_profile=r["command_profile"],
                sandbox_backend=r["sandbox_backend"],
                test_type=r["test_type"],
                state=r["state"],
                duration_ms=int(r["duration_ms"]),
                passed_count=int(r["passed_count"]),
                failed_count=int(r["failed_count"]),
                skipped_count=int(r["skipped_count"]),
                pre_existing_failures=int(r["pre_existing_failures"]),
                introduced_failures=int(r["introduced_failures"]),
                output_truncated=bool(r["output_truncated"]),
                cleanup_state=r["cleanup_state"],
                retry_count=int(r["retry_count"]),
                summary=r["summary"],
                created_at=r["created_at"],
            )
            for r in rows
        ]

    def get_test_plan(self, task_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_coding_test_plans WHERE task_id = ?", (task_id,)
            ).fetchone()
        if row is None:
            return None
        return {
            "test_plan_id": row["test_plan_id"],
            "categories": json.loads(row["categories_json"] or "[]"),
            "command_profiles": json.loads(row["command_profiles_json"] or "[]"),
        }

    def save_review(self, rev: CodingReviewRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_coding_reviews (
                    review_id, task_id, review_kind, checklist_json,
                    uncertainty_notes_json, independent_package_json,
                    self_approved, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rev.review_id,
                    rev.task_id,
                    rev.review_kind,
                    json.dumps(rev.checklist),
                    json.dumps(rev.uncertainty_notes),
                    json.dumps(rev.independent_package) if rev.independent_package else None,
                    int(rev.self_approved),
                    rev.created_at,
                ),
            )

    def save_completion_report(self, rep: CodingCompletionReport) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_coding_completion_reports (
                    report_id, task_id, summary, changed_files_json,
                    test_run_ids_json, git_proposals_json, warnings_json,
                    limitations_json, rollback_note, state, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rep.report_id,
                    rep.task_id,
                    rep.summary,
                    json.dumps(rep.changed_files),
                    json.dumps(rep.test_run_ids),
                    json.dumps(rep.git_proposals),
                    json.dumps(rep.warnings),
                    json.dumps(rep.limitations),
                    rep.rollback_note,
                    rep.state.value,
                    rep.created_at,
                ),
            )

    def save_evaluation(
        self,
        *,
        evaluation_id: str,
        suite_name: str,
        agent_version: str,
        total_cases: int,
        passed_cases: int,
        failed_cases: int,
        metrics: dict[str, Any],
        status: str,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_coding_evaluations (
                    evaluation_id, suite_name, agent_version, total_cases,
                    passed_cases, failed_cases, metrics_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    evaluation_id,
                    suite_name,
                    agent_version,
                    total_cases,
                    passed_cases,
                    failed_cases,
                    json.dumps(metrics),
                    status,
                    now,
                ),
            )
