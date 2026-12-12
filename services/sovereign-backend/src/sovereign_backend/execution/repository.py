"""
SQLite repository for Step 49: Execution, Retry, Recovery, and Rollback.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from sovereign_backend.execution.models import (
    ExecutionAttemptRecord,
    ExecutionFallbackTransitionRecord,
    ExecutionHumanCheckpointRecord,
    ExecutionRecoveryCheckpointRecord,
    ExecutionRetryDecisionRecord,
    ExecutionRollbackActionRecord,
    ExecutionRollbackRecord,
    ExecutionRunRecord,
    ExecutionRunStepRecord,
    ExecutionStepOutputRecord,
)


class ExecutionRepository:
    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # ── Runs ─────────────────────────────────────────────────────────────────

    def create_run(self, run: ExecutionRunRecord, steps: list[ExecutionRunStepRecord]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_execution_runs (
                    execution_run_id, plan_id, plan_revision, state, total_steps,
                    completed_steps, total_retries, max_retries_per_run, total_output_bytes,
                    current_step_id, error_code, error_message, interrupted_reason,
                    outcome_unknown_warning, created_at, started_at, completed_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run.execution_run_id, run.plan_id, run.plan_revision, run.state,
                    run.total_steps, run.completed_steps, run.total_retries,
                    run.max_retries_per_run, run.total_output_bytes, run.current_step_id,
                    run.error_code, run.error_message, run.interrupted_reason,
                    1 if run.outcome_unknown_warning else 0,
                    run.created_at, run.started_at, run.completed_at, run.updated_at,
                ),
            )
            for step in steps:
                conn.execute(
                    """
                    INSERT INTO sovereign_execution_run_steps (
                        execution_step_id, execution_run_id, plan_step_id, step_order,
                        execution_kind, agent_id, skill_id, selection_decision_id,
                        authorization_grant_id, state, result_state, current_target_kind,
                        current_target_id, attempt_count, retry_count, fallback_count,
                        active_output_id, error_code, error_message, started_at, completed_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        step.execution_step_id, step.execution_run_id, step.plan_step_id,
                        step.step_order, step.execution_kind, step.agent_id, step.skill_id,
                        step.selection_decision_id, step.authorization_grant_id, step.state,
                        step.result_state, step.current_target_kind, step.current_target_id,
                        step.attempt_count, step.retry_count, step.fallback_count,
                        step.active_output_id, step.error_code, step.error_message,
                        step.started_at, step.completed_at, step.updated_at,
                    ),
                )
            conn.commit()

    def get_run(self, execution_run_id: str) -> ExecutionRunRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_execution_runs WHERE execution_run_id = ?",
                (execution_run_id,),
            ).fetchone()
            return self._row_to_run(row) if row else None

    def list_runs(self, *, plan_id: str | None = None, limit: int = 50) -> list[ExecutionRunRecord]:
        with self._connect() as conn:
            if plan_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_execution_runs WHERE plan_id = ? ORDER BY created_at DESC LIMIT ?",
                    (plan_id, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_execution_runs ORDER BY created_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            return [self._row_to_run(r) for r in rows]

    def update_run(self, run: ExecutionRunRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_execution_runs
                SET state = ?, completed_steps = ?, total_retries = ?, total_output_bytes = ?,
                    current_step_id = ?, error_code = ?, error_message = ?,
                    interrupted_reason = ?, outcome_unknown_warning = ?,
                    started_at = ?, completed_at = ?, updated_at = ?
                WHERE execution_run_id = ?
                """,
                (
                    run.state, run.completed_steps, run.total_retries, run.total_output_bytes,
                    run.current_step_id, run.error_code, run.error_message,
                    run.interrupted_reason, 1 if run.outcome_unknown_warning else 0,
                    run.started_at, run.completed_at, run.updated_at,
                    run.execution_run_id,
                ),
            )
            conn.commit()

    # ── Steps ────────────────────────────────────────────────────────────────

    def list_steps(self, execution_run_id: str) -> list[ExecutionRunStepRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_execution_run_steps WHERE execution_run_id = ? ORDER BY step_order ASC",
                (execution_run_id,),
            ).fetchall()
            return [self._row_to_step(r) for r in rows]

    def update_step(self, step: ExecutionRunStepRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_execution_run_steps
                SET state = ?, result_state = ?, current_target_kind = ?, current_target_id = ?,
                    attempt_count = ?, retry_count = ?, fallback_count = ?, active_output_id = ?,
                    error_code = ?, error_message = ?, started_at = ?, completed_at = ?, updated_at = ?
                WHERE execution_step_id = ?
                """,
                (
                    step.state, step.result_state, step.current_target_kind, step.current_target_id,
                    step.attempt_count, step.retry_count, step.fallback_count, step.active_output_id,
                    step.error_code, step.error_message, step.started_at, step.completed_at,
                    step.updated_at, step.execution_step_id,
                ),
            )
            conn.commit()

    # ── Attempts, Retries, Fallbacks ─────────────────────────────────────────

    def record_attempt(self, attempt: ExecutionAttemptRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_execution_attempts (
                    attempt_id, execution_run_id, execution_step_id, attempt_number,
                    target_kind, target_id, provider_id, model_id, status,
                    failure_category, retryable, duration_ms, error_code, error_message,
                    started_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    attempt.attempt_id, attempt.execution_run_id, attempt.execution_step_id,
                    attempt.attempt_number, attempt.target_kind, attempt.target_id,
                    attempt.provider_id, attempt.model_id, attempt.status,
                    attempt.failure_category, 1 if attempt.retryable else 0,
                    attempt.duration_ms, attempt.error_code, attempt.error_message,
                    attempt.started_at, attempt.completed_at,
                ),
            )
            conn.commit()

    def list_attempts(self, execution_run_id: str) -> list[ExecutionAttemptRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_execution_attempts WHERE execution_run_id = ? ORDER BY started_at ASC",
                (execution_run_id,),
            ).fetchall()
            return [
                ExecutionAttemptRecord(
                    attempt_id=r["attempt_id"],
                    execution_run_id=r["execution_run_id"],
                    execution_step_id=r["execution_step_id"],
                    attempt_number=r["attempt_number"],
                    target_kind=r["target_kind"],
                    target_id=r["target_id"],
                    provider_id=r["provider_id"],
                    model_id=r["model_id"],
                    status=r["status"],
                    failure_category=r["failure_category"],
                    retryable=bool(r["retryable"]),
                    duration_ms=r["duration_ms"],
                    error_code=r["error_code"],
                    error_message=r["error_message"],
                    started_at=r["started_at"],
                    completed_at=r["completed_at"],
                )
                for r in rows
            ]

    def record_retry_decision(self, rec: ExecutionRetryDecisionRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_execution_retry_decisions (
                    retry_decision_id, execution_run_id, execution_step_id, attempt_number,
                    failure_category, should_retry, backoff_ms, reason, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec.retry_decision_id, rec.execution_run_id, rec.execution_step_id,
                    rec.attempt_number, rec.failure_category, 1 if rec.should_retry else 0,
                    rec.backoff_ms, rec.reason, rec.created_at,
                ),
            )
            conn.commit()

    def record_fallback_transition(self, rec: ExecutionFallbackTransitionRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_execution_fallback_transitions (
                    transition_id, execution_run_id, execution_step_id, from_target_kind,
                    from_target_id, to_target_kind, to_target_id, reason, approved, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec.transition_id, rec.execution_run_id, rec.execution_step_id,
                    rec.from_target_kind, rec.from_target_id, rec.to_target_kind,
                    rec.to_target_id, rec.reason, 1 if rec.approved else 0, rec.created_at,
                ),
            )
            conn.commit()

    # ── Outputs ──────────────────────────────────────────────────────────────

    def add_output(self, output: ExecutionStepOutputRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_execution_step_outputs
                SET is_active = 0, superseded_by_output_id = ?
                WHERE execution_step_id = ? AND is_active = 1
                """,
                (output.output_id, output.execution_step_id),
            )
            conn.execute(
                """
                INSERT INTO sovereign_execution_step_outputs (
                    output_id, execution_run_id, execution_step_id, plan_step_id,
                    output_index, content_type, content_text, byte_size,
                    content_sha256, is_active, superseded_by_output_id, rolled_back, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    output.output_id, output.execution_run_id, output.execution_step_id,
                    output.plan_step_id, output.output_index, output.content_type,
                    output.content_text, output.byte_size, output.content_sha256,
                    1 if output.is_active else 0, output.superseded_by_output_id,
                    1 if output.rolled_back else 0, output.created_at,
                ),
            )
            conn.commit()

    def list_outputs(self, execution_run_id: str) -> list[ExecutionStepOutputRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_execution_step_outputs WHERE execution_run_id = ? ORDER BY output_index ASC",
                (execution_run_id,),
            ).fetchall()
            return [
                ExecutionStepOutputRecord(
                    output_id=r["output_id"],
                    execution_run_id=r["execution_run_id"],
                    execution_step_id=r["execution_step_id"],
                    plan_step_id=r["plan_step_id"],
                    output_index=r["output_index"],
                    content_type=r["content_type"],
                    content_text=r["content_text"],
                    byte_size=r["byte_size"],
                    content_sha256=r["content_sha256"],
                    is_active=bool(r["is_active"]),
                    superseded_by_output_id=r["superseded_by_output_id"],
                    rolled_back=bool(r["rolled_back"]),
                    created_at=r["created_at"],
                )
                for r in rows
            ]

    # ── Human Checkpoints ────────────────────────────────────────────────────

    def create_human_checkpoint(self, cp: ExecutionHumanCheckpointRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_execution_human_checkpoints (
                    checkpoint_id, execution_run_id, execution_step_id, plan_step_id,
                    status, prompt_summary, decision_note, decided_by, created_at, decided_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cp.checkpoint_id, cp.execution_run_id, cp.execution_step_id,
                    cp.plan_step_id, cp.status, cp.prompt_summary, cp.decision_note,
                    cp.decided_by, cp.created_at, cp.decided_at,
                ),
            )
            conn.commit()

    def get_human_checkpoint(self, checkpoint_id: str) -> ExecutionHumanCheckpointRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_execution_human_checkpoints WHERE checkpoint_id = ?",
                (checkpoint_id,),
            ).fetchone()
            return self._row_to_human_cp(row) if row else None

    def list_human_checkpoints(self, execution_run_id: str) -> list[ExecutionHumanCheckpointRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_execution_human_checkpoints WHERE execution_run_id = ? ORDER BY created_at ASC",
                (execution_run_id,),
            ).fetchall()
            return [self._row_to_human_cp(r) for r in rows]

    def update_human_checkpoint(self, cp: ExecutionHumanCheckpointRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_execution_human_checkpoints
                SET status = ?, decision_note = ?, decided_by = ?, decided_at = ?
                WHERE checkpoint_id = ?
                """,
                (cp.status, cp.decision_note, cp.decided_by, cp.decided_at, cp.checkpoint_id),
            )
            conn.commit()

    # ── Recovery Checkpoints ─────────────────────────────────────────────────

    def create_recovery_checkpoint(self, rec: ExecutionRecoveryCheckpointRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_execution_recovery_checkpoints (
                    recovery_checkpoint_id, execution_run_id, last_completed_step_id,
                    next_plan_step_id, run_state_snapshot_json, step_states_json,
                    outcome_unknown_flag, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec.recovery_checkpoint_id, rec.execution_run_id,
                    rec.last_completed_step_id, rec.next_plan_step_id,
                    rec.run_state_snapshot_json, rec.step_states_json,
                    1 if rec.outcome_unknown_flag else 0, rec.created_at,
                ),
            )
            conn.commit()

    def list_recovery_checkpoints(self, execution_run_id: str) -> list[ExecutionRecoveryCheckpointRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_execution_recovery_checkpoints WHERE execution_run_id = ? ORDER BY created_at ASC",
                (execution_run_id,),
            ).fetchall()
            return [
                ExecutionRecoveryCheckpointRecord(
                    recovery_checkpoint_id=r["recovery_checkpoint_id"],
                    execution_run_id=r["execution_run_id"],
                    last_completed_step_id=r["last_completed_step_id"],
                    next_plan_step_id=r["next_plan_step_id"],
                    run_state_snapshot_json=r["run_state_snapshot_json"],
                    step_states_json=r["step_states_json"],
                    outcome_unknown_flag=bool(r["outcome_unknown_flag"]),
                    created_at=r["created_at"],
                )
                for r in rows
            ]

    def mark_orphaned_runs_interrupted(self, now_iso: str) -> int:
        """Startup orphan prevention: mark any in-flight runs as interrupted."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT execution_run_id, current_step_id FROM sovereign_execution_runs WHERE state IN ('queued', 'validating', 'running', 'cancelling')"
            ).fetchall()
            count = 0
            for r in rows:
                run_id = r["execution_run_id"]
                cur_step_id = r["current_step_id"]
                unknown_ext = 0
                if cur_step_id:
                    st = conn.execute(
                        "SELECT execution_kind, current_target_kind FROM sovereign_execution_run_steps WHERE execution_step_id = ?",
                        (cur_step_id,),
                    ).fetchone()
                    if st and (st["execution_kind"] == "external-provider" or st["current_target_kind"] == "external-provider"):
                        unknown_ext = 1
                conn.execute(
                    """
                    UPDATE sovereign_execution_runs
                    SET state = 'interrupted',
                        interrupted_reason = 'backend_restarted_during_execution',
                        outcome_unknown_warning = CASE WHEN outcome_unknown_warning = 1 OR ? = 1 THEN 1 ELSE 0 END,
                        updated_at = ?
                    WHERE execution_run_id = ?
                    """,
                    (unknown_ext, now_iso, run_id),
                )
                count += 1
            conn.commit()
            return count

    # ── Rollback ─────────────────────────────────────────────────────────────

    def apply_rollback(
        self,
        rollback: ExecutionRollbackRecord,
        actions: list[ExecutionRollbackActionRecord],
        *,
        step_ids_to_rollback: list[str],
        now_iso: str,
    ) -> int:
        with self._connect() as conn:
            superseded_count = 0
            if step_ids_to_rollback:
                placeholders = ",".join("?" for _ in step_ids_to_rollback)
                cur = conn.execute(
                    f"""
                    UPDATE sovereign_execution_step_outputs
                    SET is_active = 0, rolled_back = 1
                    WHERE execution_run_id = ? AND execution_step_id IN ({placeholders}) AND rolled_back = 0
                    """,
                    [rollback.execution_run_id, *step_ids_to_rollback],
                )
                superseded_count = cur.rowcount or 0
                conn.execute(
                    f"""
                    UPDATE sovereign_execution_run_steps
                    SET state = 'rolled-back', result_state = 'rolled-back', active_output_id = NULL, updated_at = ?
                    WHERE execution_run_id = ? AND execution_step_id IN ({placeholders})
                    """,
                    [now_iso, rollback.execution_run_id, *step_ids_to_rollback],
                )
            conn.execute(
                """
                INSERT INTO sovereign_execution_rollbacks (
                    rollback_id, execution_run_id, scope, target_step_id, reason,
                    status, superseded_output_count, created_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rollback.rollback_id, rollback.execution_run_id, rollback.scope,
                    rollback.target_step_id, rollback.reason, rollback.status,
                    superseded_count, rollback.created_at, rollback.completed_at,
                ),
            )
            for act in actions:
                conn.execute(
                    """
                    INSERT INTO sovereign_execution_rollback_actions (
                        action_id, rollback_id, execution_run_id, action_kind,
                        target_id, status, detail, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        act.action_id, act.rollback_id, act.execution_run_id,
                        act.action_kind, act.target_id, act.status, act.detail, act.created_at,
                    ),
                )
            conn.execute(
                """
                UPDATE sovereign_execution_runs
                SET state = 'rolled-back', updated_at = ?
                WHERE execution_run_id = ?
                """,
                (now_iso, rollback.execution_run_id),
            )
            conn.commit()
            return superseded_count

    def list_rollbacks(self, execution_run_id: str) -> list[ExecutionRollbackRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_execution_rollbacks WHERE execution_run_id = ? ORDER BY created_at DESC",
                (execution_run_id,),
            ).fetchall()
            return [
                ExecutionRollbackRecord(
                    rollback_id=r["rollback_id"],
                    execution_run_id=r["execution_run_id"],
                    scope=r["scope"],
                    target_step_id=r["target_step_id"],
                    reason=r["reason"],
                    status=r["status"],
                    superseded_output_count=r["superseded_output_count"],
                    created_at=r["created_at"],
                    completed_at=r["completed_at"],
                )
                for r in rows
            ]

    # ── Row Mappers ──────────────────────────────────────────────────────────

    @staticmethod
    def _row_to_run(r: sqlite3.Row) -> ExecutionRunRecord:
        return ExecutionRunRecord(
            execution_run_id=r["execution_run_id"],
            plan_id=r["plan_id"],
            plan_revision=r["plan_revision"],
            state=r["state"],
            total_steps=r["total_steps"],
            completed_steps=r["completed_steps"],
            total_retries=r["total_retries"],
            max_retries_per_run=r["max_retries_per_run"],
            total_output_bytes=r["total_output_bytes"],
            current_step_id=r["current_step_id"],
            error_code=r["error_code"],
            error_message=r["error_message"],
            interrupted_reason=r["interrupted_reason"],
            outcome_unknown_warning=bool(r["outcome_unknown_warning"]),
            created_at=r["created_at"],
            started_at=r["started_at"],
            completed_at=r["completed_at"],
            updated_at=r["updated_at"],
        )

    @staticmethod
    def _row_to_step(r: sqlite3.Row) -> ExecutionRunStepRecord:
        return ExecutionRunStepRecord(
            execution_step_id=r["execution_step_id"],
            execution_run_id=r["execution_run_id"],
            plan_step_id=r["plan_step_id"],
            step_order=r["step_order"],
            execution_kind=r["execution_kind"],
            agent_id=r["agent_id"],
            skill_id=r["skill_id"],
            selection_decision_id=r["selection_decision_id"],
            authorization_grant_id=r["authorization_grant_id"],
            state=r["state"],
            result_state=r["result_state"],
            current_target_kind=r["current_target_kind"],
            current_target_id=r["current_target_id"],
            attempt_count=r["attempt_count"],
            retry_count=r["retry_count"],
            fallback_count=r["fallback_count"],
            active_output_id=r["active_output_id"],
            error_code=r["error_code"],
            error_message=r["error_message"],
            started_at=r["started_at"],
            completed_at=r["completed_at"],
            updated_at=r["updated_at"],
        )

    @staticmethod
    def _row_to_human_cp(r: sqlite3.Row) -> ExecutionHumanCheckpointRecord:
        return ExecutionHumanCheckpointRecord(
            checkpoint_id=r["checkpoint_id"],
            execution_run_id=r["execution_run_id"],
            execution_step_id=r["execution_step_id"],
            plan_step_id=r["plan_step_id"],
            status=r["status"],
            prompt_summary=r["prompt_summary"],
            decision_note=r["decision_note"],
            decided_by=r["decided_by"],
            created_at=r["created_at"],
            decided_at=r["decided_at"],
        )
