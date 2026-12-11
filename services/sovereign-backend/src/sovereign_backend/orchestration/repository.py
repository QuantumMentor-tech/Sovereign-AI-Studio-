"""
SQLite repository for Phase 8 Step 44 task requests, classifications,
routing decisions, candidates, and policy evaluations.
"""
from __future__ import annotations

import json
from pathlib import Path
import sqlite3

from sovereign_backend.database.connection import open_connection
from sovereign_backend.orchestration.models import (
    PolicyEvaluationRecord,
    RoutingCandidateRecord,
    RoutingDecisionRecord,
    RoutingDecisionState,
    TaskClassificationRecord,
    TaskRequestRecord,
)


class TaskRoutingRepository:
    def __init__(self, db_path: Path | str, *, busy_timeout_ms: int = 5000) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def save_task_request(self, req: TaskRequestRecord) -> TaskRequestRecord:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_task_requests (
                    task_request_id, project_id, workspace_id, session_id,
                    request_origin, request_text, requested_output_kind,
                    explicit_provider_preference, explicit_local_preference,
                    allow_external_processing, status, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    req.task_request_id,
                    req.project_id,
                    req.workspace_id,
                    req.session_id,
                    req.request_origin,
                    req.request_text,
                    req.requested_output_kind,
                    req.explicit_provider_preference,
                    1 if req.explicit_local_preference else 0,
                    1 if req.allow_external_processing else 0,
                    req.status,
                    req.revision,
                    req.created_at,
                    req.updated_at,
                ),
            )
            conn.commit()
        return req

    def get_task_request(self, task_request_id: str) -> TaskRequestRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_task_requests WHERE task_request_id = ?",
                (task_request_id,),
            ).fetchone()
        return self._row_to_task_request(row) if row is not None else None

    def list_task_requests(
        self,
        *,
        project_id: str | None = None,
        status: str | None = None,
        limit: int = 50,
    ) -> list[TaskRequestRecord]:
        sql = "SELECT * FROM sovereign_task_requests WHERE 1=1"
        params: list[object] = []
        if project_id:
            sql += " AND project_id = ?"
            params.append(project_id)
        if status:
            sql += " AND status = ?"
            params.append(status)
        sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(max(1, min(limit, 200)))
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_task_request(r) for r in rows]

    def save_classification(self, cls: TaskClassificationRecord) -> TaskClassificationRecord:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_task_classifications (
                    classification_id, task_request_id, classifier_version,
                    primary_intent, intent_subtype, complexity_band,
                    ambiguity_state, sensitivity_category,
                    capability_requirements_json, confidence, warning_codes_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cls.classification_id,
                    cls.task_request_id,
                    cls.classifier_version,
                    cls.primary_intent,
                    cls.intent_subtype,
                    cls.complexity_band,
                    cls.ambiguity_state,
                    cls.sensitivity_category,
                    json.dumps(cls.capability_requirements),
                    cls.confidence,
                    json.dumps(cls.warning_codes),
                    cls.created_at,
                ),
            )
            conn.commit()
        return cls

    def get_latest_classification(self, task_request_id: str) -> TaskClassificationRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT * FROM sovereign_task_classifications
                WHERE task_request_id = ?
                ORDER BY created_at DESC LIMIT 1
                """,
                (task_request_id,),
            ).fetchone()
        return self._row_to_classification(row) if row is not None else None

    def save_routing_decision(self, decision: RoutingDecisionRecord) -> RoutingDecisionRecord:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_routing_decisions (
                    routing_decision_id, task_request_id, classification_id,
                    router_version, recommended_route_type, recommended_target_id,
                    decision_state, summary, primary_reasons_json, warning_codes_json,
                    human_action_required, expires_at, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    decision.routing_decision_id,
                    decision.task_request_id,
                    decision.classification_id,
                    decision.router_version,
                    decision.recommended_route_type,
                    decision.recommended_target_id,
                    decision.decision_state,
                    decision.summary,
                    json.dumps(decision.primary_reasons),
                    json.dumps(decision.warning_codes),
                    1 if decision.human_action_required else 0,
                    decision.expires_at,
                    decision.revision,
                    decision.created_at,
                    decision.updated_at,
                ),
            )
            for cand in decision.candidates:
                conn.execute(
                    """
                    INSERT INTO sovereign_routing_candidates (
                        routing_candidate_id, routing_decision_id, route_type,
                        target_id, eligible, score, capability_matches_json,
                        blocking_reasons_json, warning_codes_json,
                        privacy_state, cost_state, availability_state, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        cand.routing_candidate_id,
                        decision.routing_decision_id,
                        cand.route_type,
                        cand.target_id,
                        1 if cand.eligible else 0,
                        cand.score,
                        json.dumps(cand.capability_matches),
                        json.dumps(cand.blocking_reasons),
                        json.dumps(cand.warning_codes),
                        cand.privacy_state,
                        cand.cost_state,
                        cand.availability_state,
                        cand.created_at,
                    ),
                )
            for ev in decision.policy_evaluations:
                conn.execute(
                    """
                    INSERT INTO sovereign_routing_policy_evaluations (
                        policy_evaluation_id, routing_decision_id, policy_id,
                        policy_version, result, safe_reason_code, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ev.policy_evaluation_id,
                        decision.routing_decision_id,
                        ev.policy_id,
                        ev.policy_version,
                        ev.result,
                        ev.safe_reason_code,
                        ev.created_at,
                    ),
                )
            conn.commit()
        return decision

    def get_routing_decision(self, routing_decision_id: str) -> RoutingDecisionRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_routing_decisions WHERE routing_decision_id = ?",
                (routing_decision_id,),
            ).fetchone()
            if row is None:
                return None
            cand_rows = conn.execute(
                "SELECT * FROM sovereign_routing_candidates WHERE routing_decision_id = ? ORDER BY score DESC",
                (routing_decision_id,),
            ).fetchall()
            eval_rows = conn.execute(
                "SELECT * FROM sovereign_routing_policy_evaluations WHERE routing_decision_id = ?",
                (routing_decision_id,),
            ).fetchall()
        return self._row_to_decision(row, cand_rows, eval_rows)

    def update_decision_state(
        self,
        *,
        routing_decision_id: str,
        new_state: RoutingDecisionState,
        expected_revision: int | None = None,
        updated_at: str,
    ) -> RoutingDecisionRecord | None:
        with self._connect() as conn:
            if expected_revision is not None:
                cur = conn.execute(
                    """
                    UPDATE sovereign_routing_decisions
                    SET decision_state = ?, revision = revision + 1, updated_at = ?
                    WHERE routing_decision_id = ? AND revision = ?
                    """,
                    (new_state, updated_at, routing_decision_id, expected_revision),
                )
            else:
                cur = conn.execute(
                    """
                    UPDATE sovereign_routing_decisions
                    SET decision_state = ?, revision = revision + 1, updated_at = ?
                    WHERE routing_decision_id = ?
                    """,
                    (new_state, updated_at, routing_decision_id),
                )
            conn.commit()
            if cur.rowcount == 0:
                return None
        return self.get_routing_decision(routing_decision_id)

    def supersede_active_decisions(self, task_request_id: str, updated_at: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_routing_decisions
                SET decision_state = 'superseded', revision = revision + 1, updated_at = ?
                WHERE task_request_id = ?
                  AND decision_state IN ('draft', 'recommended', 'awaiting-confirmation')
                """,
                (updated_at, task_request_id),
            )
            conn.commit()

    @staticmethod
    def _row_to_task_request(row: sqlite3.Row) -> TaskRequestRecord:
        return TaskRequestRecord(
            task_request_id=str(row["task_request_id"]),
            project_id=str(row["project_id"]) if row["project_id"] else None,
            workspace_id=str(row["workspace_id"]) if row["workspace_id"] else None,
            session_id=str(row["session_id"]) if row["session_id"] else None,
            request_origin=str(row["request_origin"]),  # type: ignore[arg-type]
            request_text=str(row["request_text"]),
            requested_output_kind=str(row["requested_output_kind"]),  # type: ignore[arg-type]
            explicit_provider_preference=str(row["explicit_provider_preference"]) if row["explicit_provider_preference"] else None,
            explicit_local_preference=bool(row["explicit_local_preference"]),
            allow_external_processing=bool(row["allow_external_processing"]),
            status=str(row["status"]),  # type: ignore[arg-type]
            revision=int(row["revision"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )

    @staticmethod
    def _row_to_classification(row: sqlite3.Row) -> TaskClassificationRecord:
        return TaskClassificationRecord(
            classification_id=str(row["classification_id"]),
            task_request_id=str(row["task_request_id"]),
            classifier_version=str(row["classifier_version"]),
            primary_intent=str(row["primary_intent"]),  # type: ignore[arg-type]
            intent_subtype=str(row["intent_subtype"]) if row["intent_subtype"] else None,
            complexity_band=str(row["complexity_band"]),  # type: ignore[arg-type]
            ambiguity_state=str(row["ambiguity_state"]),  # type: ignore[arg-type]
            sensitivity_category=str(row["sensitivity_category"]),  # type: ignore[arg-type]
            capability_requirements=json.loads(str(row["capability_requirements_json"])),
            confidence=str(row["confidence"]),  # type: ignore[arg-type]
            warning_codes=json.loads(str(row["warning_codes_json"])),
            created_at=str(row["created_at"]),
        )

    @staticmethod
    def _row_to_decision(
        row: sqlite3.Row,
        cand_rows: list[sqlite3.Row],
        eval_rows: list[sqlite3.Row],
    ) -> RoutingDecisionRecord:
        candidates = [
            RoutingCandidateRecord(
                routing_candidate_id=str(cr["routing_candidate_id"]),
                routing_decision_id=str(cr["routing_decision_id"]),
                route_type=str(cr["route_type"]),  # type: ignore[arg-type]
                target_id=str(cr["target_id"]) if cr["target_id"] else None,
                target_display_name=str(cr["target_id"] or cr["route_type"]),
                eligible=bool(cr["eligible"]),
                score=float(cr["score"]) if cr["score"] is not None else None,
                score_breakdown={},
                capability_matches=json.loads(str(cr["capability_matches_json"])),
                blocking_reasons=json.loads(str(cr["blocking_reasons_json"])),
                warning_codes=json.loads(str(cr["warning_codes_json"])),
                privacy_state=str(cr["privacy_state"]),
                cost_state=str(cr["cost_state"]),
                availability_state=str(cr["availability_state"]),
                estimated_input_tokens=0,
                estimated_output_tokens=0,
                created_at=str(cr["created_at"]),
            )
            for cr in cand_rows
        ]
        evals = [
            PolicyEvaluationRecord(
                policy_evaluation_id=str(er["policy_evaluation_id"]),
                routing_decision_id=str(er["routing_decision_id"]),
                policy_id=str(er["policy_id"]),
                policy_version=str(er["policy_version"]),
                result=str(er["result"]),  # type: ignore[arg-type]
                safe_reason_code=str(er["safe_reason_code"]) if er["safe_reason_code"] else None,
                created_at=str(er["created_at"]),
            )
            for er in eval_rows
        ]
        return RoutingDecisionRecord(
            routing_decision_id=str(row["routing_decision_id"]),
            task_request_id=str(row["task_request_id"]),
            classification_id=str(row["classification_id"]),
            router_version=str(row["router_version"]),
            recommended_route_type=str(row["recommended_route_type"]),  # type: ignore[arg-type]
            recommended_target_id=str(row["recommended_target_id"]) if row["recommended_target_id"] else None,
            decision_state=str(row["decision_state"]),  # type: ignore[arg-type]
            summary=str(row["summary"]),
            primary_reasons=json.loads(str(row["primary_reasons_json"])),
            warning_codes=json.loads(str(row["warning_codes_json"])),
            human_action_required=bool(row["human_action_required"]),
            expires_at=str(row["expires_at"]),
            revision=int(row["revision"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
            candidates=candidates,
            policy_evaluations=evals,
        )
