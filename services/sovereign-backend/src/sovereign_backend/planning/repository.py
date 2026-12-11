"""
SQLite repository for Phase 8 Step 45 execution plans, steps, dependencies,
inputs, outputs, validations, and revisions.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import uuid

from sovereign_backend.database.connection import open_connection
from sovereign_backend.planning.models import (
    ExecutionPlanRecord,
    PlanDependencyRecord,
    PlanState,
    PlanStepRecord,
    PlanValidationFinding,
    StepExpectedOutput,
    StepInputBinding,
)


class PlanningRepository:
    def __init__(self, db_path: Path | str, *, busy_timeout_ms: int = 5000) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def save_plan(self, plan: ExecutionPlanRecord, *, change_summary: str = "Initial plan") -> ExecutionPlanRecord:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_execution_plans (
                    plan_id, task_request_id, routing_decision_id, plan_version,
                    title, summary, state, planning_strategy, complexity, risk_level,
                    estimated_step_count, human_checkpoint_count, supersedes_plan_id,
                    revision, created_at, updated_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    plan.plan_id,
                    plan.task_request_id,
                    plan.routing_decision_id,
                    plan.plan_version,
                    plan.title,
                    plan.summary,
                    plan.state,
                    plan.planning_strategy,
                    plan.complexity,
                    plan.risk_level,
                    plan.estimated_step_count,
                    plan.human_checkpoint_count,
                    plan.supersedes_plan_id,
                    plan.revision,
                    plan.created_at,
                    plan.updated_at,
                    plan.expires_at,
                ),
            )
            for s in plan.steps:
                self._insert_step(conn, s)
            for d in plan.dependencies:
                conn.execute(
                    """
                    INSERT INTO sovereign_execution_plan_dependencies (
                        dependency_id, plan_id, predecessor_step_id, successor_step_id, created_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (d.dependency_id, d.plan_id, d.predecessor_step_id, d.successor_step_id, d.created_at),
                )
            for v in plan.validations:
                self._insert_validation(conn, v)
            conn.execute(
                """
                INSERT INTO sovereign_execution_plan_revisions (
                    revision_record_id, plan_id, revision_number, prior_plan_id, change_summary, created_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    f"prev-{uuid.uuid4().hex}",
                    plan.plan_id,
                    plan.revision,
                    plan.supersedes_plan_id,
                    change_summary,
                    plan.created_at,
                ),
            )
            conn.commit()
        loaded = self.get_plan(plan.plan_id)
        assert loaded is not None
        return loaded

    def get_plan(self, plan_id: str) -> ExecutionPlanRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_execution_plans WHERE plan_id = ?",
                (plan_id,),
            ).fetchone()
            if row is None:
                return None
            step_rows = conn.execute(
                "SELECT * FROM sovereign_execution_plan_steps WHERE plan_id = ? ORDER BY sequence_hint ASC, created_at ASC",
                (plan_id,),
            ).fetchall()
            dep_rows = conn.execute(
                "SELECT * FROM sovereign_execution_plan_dependencies WHERE plan_id = ?",
                (plan_id,),
            ).fetchall()
            val_rows = conn.execute(
                "SELECT * FROM sovereign_execution_plan_validations WHERE plan_id = ? ORDER BY created_at DESC",
                (plan_id,),
            ).fetchall()

            deps_by_succ: dict[str, list[str]] = {}
            deps: list[PlanDependencyRecord] = []
            for dr in dep_rows:
                dep = PlanDependencyRecord(
                    dependency_id=str(dr["dependency_id"]),
                    plan_id=str(dr["plan_id"]),
                    predecessor_step_id=str(dr["predecessor_step_id"]),
                    successor_step_id=str(dr["successor_step_id"]),
                    created_at=str(dr["created_at"]),
                )
                deps.append(dep)
                deps_by_succ.setdefault(dep.successor_step_id, []).append(dep.predecessor_step_id)

            steps: list[PlanStepRecord] = []
            for sr in step_rows:
                sid = str(sr["plan_step_id"])
                in_rows = conn.execute(
                    "SELECT * FROM sovereign_execution_plan_inputs WHERE plan_step_id = ?",
                    (sid,),
                ).fetchall()
                out_rows = conn.execute(
                    "SELECT * FROM sovereign_execution_plan_outputs WHERE plan_step_id = ?",
                    (sid,),
                ).fetchall()
                steps.append(
                    PlanStepRecord(
                        plan_step_id=sid,
                        plan_id=str(sr["plan_id"]),
                        sequence_hint=int(sr["sequence_hint"]),
                        title=str(sr["title"]),
                        description=str(sr["description"]),
                        step_kind=str(sr["step_kind"]),  # type: ignore[arg-type]
                        required_capabilities=json.loads(str(sr["required_capabilities_json"])),
                        preferred_route_type=str(sr["preferred_route_type"]) if sr["preferred_route_type"] else None,
                        preferred_target_id=str(sr["preferred_target_id"]) if sr["preferred_target_id"] else None,
                        input_bindings=[
                            StepInputBinding(
                                plan_step_input_id=str(ir["plan_step_input_id"]),
                                plan_step_id=sid,
                                input_key=str(ir["input_key"]),
                                input_kind=str(ir["input_kind"]),  # type: ignore[arg-type]
                                source_reference=str(ir["source_reference"]),
                                required=bool(ir["required"]),
                                description=str(ir["description"]),
                            )
                            for ir in in_rows
                        ],
                        expected_outputs=[
                            StepExpectedOutput(
                                plan_step_output_id=str(orr["plan_step_output_id"]),
                                plan_step_id=sid,
                                output_key=str(orr["output_key"]),
                                output_kind=str(orr["output_kind"]),  # type: ignore[arg-type]
                                required=bool(orr["required"]),
                                description=str(orr["description"]),
                                maximum_size_hint=str(orr["maximum_size_hint"]),
                            )
                            for orr in out_rows
                        ],
                        dependencies=deps_by_succ.get(sid, []),
                        risk_level=str(sr["risk_level"]),  # type: ignore[arg-type]
                        requires_human_confirmation=bool(sr["requires_human_confirmation"]),
                        requires_human_review=bool(sr["requires_human_review"]),
                        estimated_effort=str(sr["estimated_effort"]),  # type: ignore[arg-type]
                        state=str(sr["state"]),  # type: ignore[arg-type]
                        revision=int(sr["revision"]),
                        created_at=str(sr["created_at"]),
                        updated_at=str(sr["updated_at"]),
                    )
                )

            validations = [
                PlanValidationFinding(
                    validation_id=str(vr["validation_id"]),
                    plan_id=str(vr["plan_id"]),
                    category=str(vr["category"]),  # type: ignore[arg-type]
                    result=str(vr["result"]),  # type: ignore[arg-type]
                    step_id=str(vr["step_id"]) if vr["step_id"] else None,
                    message=str(vr["message"]),
                    created_at=str(vr["created_at"]),
                )
                for vr in val_rows
            ]

        return ExecutionPlanRecord(
            plan_id=str(row["plan_id"]),
            task_request_id=str(row["task_request_id"]),
            routing_decision_id=str(row["routing_decision_id"]) if row["routing_decision_id"] else None,
            plan_version=int(row["plan_version"]),
            title=str(row["title"]),
            summary=str(row["summary"]),
            state=str(row["state"]),  # type: ignore[arg-type]
            planning_strategy=str(row["planning_strategy"]),  # type: ignore[arg-type]
            complexity=str(row["complexity"]),
            risk_level=str(row["risk_level"]),  # type: ignore[arg-type]
            estimated_step_count=int(row["estimated_step_count"]),
            human_checkpoint_count=int(row["human_checkpoint_count"]),
            supersedes_plan_id=str(row["supersedes_plan_id"]) if row["supersedes_plan_id"] else None,
            revision=int(row["revision"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
            expires_at=str(row["expires_at"]),
            steps=steps,
            dependencies=deps,
            validations=validations,
        )

    def list_plans_for_task(self, task_request_id: str) -> list[ExecutionPlanRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT plan_id FROM sovereign_execution_plans WHERE task_request_id = ? ORDER BY created_at DESC",
                (task_request_id,),
            ).fetchall()
        out: list[ExecutionPlanRecord] = []
        for r in rows:
            p = self.get_plan(str(r["plan_id"]))
            if p is not None:
                out.append(p)
        return out

    def update_plan_state(
        self,
        *,
        plan_id: str,
        new_state: PlanState,
        expected_revision: int | None = None,
    ) -> ExecutionPlanRecord | None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            if expected_revision is not None:
                cur = conn.execute(
                    """
                    UPDATE sovereign_execution_plans
                    SET state = ?, revision = revision + 1, updated_at = ?
                    WHERE plan_id = ? AND revision = ?
                    """,
                    (new_state, now, plan_id, expected_revision),
                )
            else:
                cur = conn.execute(
                    """
                    UPDATE sovereign_execution_plans
                    SET state = ?, revision = revision + 1, updated_at = ?
                    WHERE plan_id = ?
                    """,
                    (new_state, now, plan_id),
                )
            conn.commit()
            if cur.rowcount == 0:
                return None
        return self.get_plan(plan_id)

    def replace_validations(self, plan_id: str, findings: list[PlanValidationFinding]) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM sovereign_execution_plan_validations WHERE plan_id = ?", (plan_id,))
            for f in findings:
                self._insert_validation(conn, f)
            conn.commit()

    def add_step(self, step: PlanStepRecord) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            self._insert_step(conn, step)
            conn.execute(
                """
                UPDATE sovereign_execution_plans
                SET estimated_step_count = estimated_step_count + 1,
                    revision = revision + 1,
                    updated_at = ?
                WHERE plan_id = ?
                """,
                (now, step.plan_id),
            )
            conn.commit()

    def update_step(
        self,
        *,
        plan_id: str,
        plan_step_id: str,
        title: str | None = None,
        description: str | None = None,
        sequence_hint: int | None = None,
        preferred_route_type: str | None = None,
        requires_human_confirmation: bool | None = None,
        requires_human_review: bool | None = None,
    ) -> bool:
        now = datetime.now(timezone.utc).isoformat()
        updates: list[str] = ["revision = revision + 1", "updated_at = ?"]
        params: list[object] = [now]
        if title is not None:
            updates.append("title = ?")
            params.append(title)
        if description is not None:
            updates.append("description = ?")
            params.append(description)
        if sequence_hint is not None:
            updates.append("sequence_hint = ?")
            params.append(sequence_hint)
        if preferred_route_type is not None:
            updates.append("preferred_route_type = ?")
            params.append(preferred_route_type)
        if requires_human_confirmation is not None:
            updates.append("requires_human_confirmation = ?")
            params.append(1 if requires_human_confirmation else 0)
        if requires_human_review is not None:
            updates.append("requires_human_review = ?")
            params.append(1 if requires_human_review else 0)
        params.extend([plan_step_id, plan_id])
        with self._connect() as conn:
            cur = conn.execute(
                f"UPDATE sovereign_execution_plan_steps SET {', '.join(updates)} WHERE plan_step_id = ? AND plan_id = ?",
                params,
            )
            if cur.rowcount > 0:
                conn.execute(
                    "UPDATE sovereign_execution_plans SET revision = revision + 1, updated_at = ? WHERE plan_id = ?",
                    (now, plan_id),
                )
            conn.commit()
            return cur.rowcount > 0

    def remove_step(self, *, plan_id: str, plan_step_id: str) -> bool:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_execution_plan_steps
                SET state = 'removed', revision = revision + 1, updated_at = ?
                WHERE plan_step_id = ? AND plan_id = ?
                """,
                (now, plan_step_id, plan_id),
            )
            conn.execute(
                """
                DELETE FROM sovereign_execution_plan_dependencies
                WHERE plan_id = ? AND (predecessor_step_id = ? OR successor_step_id = ?)
                """,
                (plan_id, plan_step_id, plan_step_id),
            )
            if cur.rowcount > 0:
                conn.execute(
                    "UPDATE sovereign_execution_plans SET revision = revision + 1, updated_at = ? WHERE plan_id = ?",
                    (now, plan_id),
                )
            conn.commit()
            return cur.rowcount > 0

    def add_dependency(self, dep: PlanDependencyRecord) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_execution_plan_dependencies (
                    dependency_id, plan_id, predecessor_step_id, successor_step_id, created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (dep.dependency_id, dep.plan_id, dep.predecessor_step_id, dep.successor_step_id, dep.created_at),
            )
            conn.execute(
                "UPDATE sovereign_execution_plans SET revision = revision + 1, updated_at = ? WHERE plan_id = ?",
                (now, dep.plan_id),
            )
            conn.commit()

    def remove_dependency(self, *, plan_id: str, dependency_id: str) -> bool:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                "DELETE FROM sovereign_execution_plan_dependencies WHERE dependency_id = ? AND plan_id = ?",
                (dependency_id, plan_id),
            )
            if cur.rowcount > 0:
                conn.execute(
                    "UPDATE sovereign_execution_plans SET revision = revision + 1, updated_at = ? WHERE plan_id = ?",
                    (now, plan_id),
                )
            conn.commit()
            return cur.rowcount > 0

    @staticmethod
    def _insert_step(conn: sqlite3.Connection, s: PlanStepRecord) -> None:
        conn.execute(
            """
            INSERT INTO sovereign_execution_plan_steps (
                plan_step_id, plan_id, sequence_hint, title, description,
                step_kind, required_capabilities_json, preferred_route_type, preferred_target_id,
                risk_level, requires_human_confirmation, requires_human_review,
                estimated_effort, state, revision, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                s.plan_step_id,
                s.plan_id,
                s.sequence_hint,
                s.title,
                s.description,
                s.step_kind,
                json.dumps(s.required_capabilities),
                s.preferred_route_type,
                s.preferred_target_id,
                s.risk_level,
                1 if s.requires_human_confirmation else 0,
                1 if s.requires_human_review else 0,
                s.estimated_effort,
                s.state,
                s.revision,
                s.created_at,
                s.updated_at,
            ),
        )
        for inp in s.input_bindings:
            conn.execute(
                """
                INSERT INTO sovereign_execution_plan_inputs (
                    plan_step_input_id, plan_step_id, input_key, input_kind,
                    source_reference, required, description
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    inp.plan_step_input_id,
                    s.plan_step_id,
                    inp.input_key,
                    inp.input_kind,
                    inp.source_reference,
                    1 if inp.required else 0,
                    inp.description,
                ),
            )
        for out in s.expected_outputs:
            conn.execute(
                """
                INSERT INTO sovereign_execution_plan_outputs (
                    plan_step_output_id, plan_step_id, output_key, output_kind,
                    required, description, maximum_size_hint
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    out.plan_step_output_id,
                    s.plan_step_id,
                    out.output_key,
                    out.output_kind,
                    1 if out.required else 0,
                    out.description,
                    out.maximum_size_hint,
                ),
            )

    @staticmethod
    def _insert_validation(conn: sqlite3.Connection, v: PlanValidationFinding) -> None:
        conn.execute(
            """
            INSERT INTO sovereign_execution_plan_validations (
                validation_id, plan_id, category, result, step_id, message, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (v.validation_id, v.plan_id, v.category, v.result, v.step_id, v.message, v.created_at),
        )
