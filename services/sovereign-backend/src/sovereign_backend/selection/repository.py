"""
SQLite repository for Phase 8 Step 47 Model Selection & Fallback Routing.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

from sovereign_backend.database.connection import open_connection
from sovereign_backend.selection.models import (
    ConfidenceEvidenceRecord,
    FallbackRouteRecord,
    FallbackRouteTargetRecord,
    ModelSelectionDecisionRecord,
    ModelSelectionRequestRecord,
    SelectionCandidateRecord,
    SelectionDecisionState,
)


class ModelSelectionRepository:
    def __init__(self, db_path: Path | str, *, busy_timeout_ms: int = 5000) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def ensure_policy_version(
        self,
        *,
        scoring_policy_id: str,
        scoring_policy_version: str,
        factor_weights: dict[str, float],
        hard_constraints: list[str],
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO sovereign_selection_policy_versions (
                    scoring_policy_id, scoring_policy_version,
                    factor_weights_json, hard_constraints_json, created_at
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    scoring_policy_id,
                    scoring_policy_version,
                    json.dumps(factor_weights),
                    json.dumps(hard_constraints),
                    now,
                ),
            )
            conn.commit()

    def save_request(self, req: ModelSelectionRequestRecord) -> ModelSelectionRequestRecord:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_model_selection_requests (
                    selection_request_id, task_request_id, routing_decision_id,
                    plan_id, plan_revision, plan_step_id, agent_id, agent_version,
                    skill_id, skill_version, required_capabilities_json,
                    required_input_tokens, requested_output_tokens, required_output_kind,
                    sensitivity_category, local_only, external_allowed, revision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    req.selection_request_id,
                    req.task_request_id,
                    req.routing_decision_id,
                    req.plan_id,
                    req.plan_revision,
                    req.plan_step_id,
                    req.agent_id,
                    req.agent_version,
                    req.skill_id,
                    req.skill_version,
                    json.dumps(req.required_capabilities),
                    req.required_input_tokens,
                    req.requested_output_tokens,
                    req.required_output_kind,
                    req.sensitivity_category,
                    1 if req.local_only else 0,
                    1 if req.external_allowed else 0,
                    req.revision,
                    req.created_at,
                ),
            )
            conn.commit()
        return req

    def get_request(self, selection_request_id: str) -> ModelSelectionRequestRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_model_selection_requests WHERE selection_request_id = ?",
                (selection_request_id,),
            ).fetchone()
        if row is None:
            return None
        return ModelSelectionRequestRecord(
            selection_request_id=str(row["selection_request_id"]),
            task_request_id=str(row["task_request_id"]),
            routing_decision_id=str(row["routing_decision_id"]) if row["routing_decision_id"] else None,
            plan_id=str(row["plan_id"]),
            plan_revision=int(row["plan_revision"]),
            plan_step_id=str(row["plan_step_id"]),
            agent_id=str(row["agent_id"]),
            agent_version=str(row["agent_version"]),
            skill_id=str(row["skill_id"]),
            skill_version=str(row["skill_version"]),
            required_capabilities=json.loads(str(row["required_capabilities_json"])),
            required_input_tokens=int(row["required_input_tokens"]),
            requested_output_tokens=int(row["requested_output_tokens"]),
            required_output_kind=str(row["required_output_kind"]),
            sensitivity_category=str(row["sensitivity_category"]),
            local_only=bool(row["local_only"]),
            external_allowed=bool(row["external_allowed"]),
            revision=int(row["revision"]),
            created_at=str(row["created_at"]),
        )

    def save_decision(self, dec: ModelSelectionDecisionRecord) -> ModelSelectionDecisionRecord:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_model_selection_decisions (
                    selection_decision_id, selection_request_id, scoring_policy_id,
                    scoring_policy_version, primary_candidate_id, selection_confidence,
                    decision_state, safe_summary, warning_codes_json, expires_at,
                    revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    dec.selection_decision_id,
                    dec.selection_request_id,
                    dec.scoring_policy_id,
                    dec.scoring_policy_version,
                    dec.primary_candidate_id,
                    dec.selection_confidence,
                    dec.decision_state,
                    dec.safe_summary,
                    json.dumps(dec.warning_codes),
                    dec.expires_at,
                    dec.revision,
                    dec.created_at,
                    dec.updated_at,
                ),
            )
            for c in dec.candidates:
                conn.execute(
                    """
                    INSERT INTO sovereign_model_selection_candidates (
                        candidate_id, selection_decision_id, execution_target_kind,
                        execution_target_id, runtime_or_provider_id, model_id, profile_id,
                        eligible, score, capability_match, context_fit, resource_fit,
                        provider_fit, privacy_fit, cost_fit, confidence,
                        blocking_reasons_json, warning_codes_json, score_breakdown_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        c.candidate_id,
                        dec.selection_decision_id,
                        c.execution_target_kind,
                        c.execution_target_id,
                        c.runtime_or_provider_id,
                        c.model_id,
                        c.profile_id,
                        1 if c.eligible else 0,
                        c.score,
                        c.capability_match,
                        c.context_fit,
                        c.resource_fit,
                        c.provider_fit,
                        c.privacy_fit,
                        c.cost_fit,
                        c.confidence,
                        json.dumps(c.blocking_reasons),
                        json.dumps(c.warning_codes),
                        json.dumps(c.score_breakdown),
                        c.created_at,
                    ),
                )
            for ev in dec.evidence:
                conn.execute(
                    """
                    INSERT INTO sovereign_model_selection_evidence (
                        evidence_id, selection_decision_id, candidate_id, evidence_type,
                        evidence_source, confidence, observed_value, safe_summary,
                        observed_at, expires_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ev.evidence_id,
                        dec.selection_decision_id,
                        ev.candidate_id,
                        ev.evidence_type,
                        ev.evidence_source,
                        ev.confidence,
                        ev.observed_value,
                        ev.safe_summary,
                        ev.observed_at,
                        ev.expires_at,
                    ),
                )
            if dec.fallback_route is not None:
                fr = dec.fallback_route
                conn.execute(
                    """
                    INSERT INTO sovereign_fallback_routes (
                        fallback_route_id, selection_decision_id, route_confidence,
                        route_coverage, target_count, uncovered_conditions_json,
                        status, revision, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        fr.fallback_route_id,
                        dec.selection_decision_id,
                        fr.route_confidence,
                        fr.route_coverage,
                        fr.target_count,
                        json.dumps(fr.uncovered_conditions),
                        fr.status,
                        fr.revision,
                        fr.created_at,
                        fr.updated_at,
                    ),
                )
                for tgt in fr.targets:
                    conn.execute(
                        """
                        INSERT INTO sovereign_fallback_route_targets (
                            fallback_target_id, fallback_route_id, position, candidate_id,
                            execution_target_kind, execution_target_id, target_display_name,
                            confidence, triggers_json, requires_step48_approval,
                            privacy_implication, cost_implication
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            tgt.fallback_target_id,
                            fr.fallback_route_id,
                            tgt.position,
                            tgt.candidate_id,
                            tgt.execution_target_kind,
                            tgt.execution_target_id,
                            tgt.target_display_name,
                            tgt.confidence,
                            json.dumps(tgt.triggers),
                            1 if tgt.requires_step48_approval else 0,
                            tgt.privacy_implication,
                            tgt.cost_implication,
                        ),
                    )
            conn.commit()
        loaded = self.get_decision(dec.selection_decision_id)
        assert loaded is not None
        return loaded

    def get_decision(self, selection_decision_id: str) -> ModelSelectionDecisionRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_model_selection_decisions WHERE selection_decision_id = ?",
                (selection_decision_id,),
            ).fetchone()
            if row is None:
                return None
            c_rows = conn.execute(
                "SELECT * FROM sovereign_model_selection_candidates WHERE selection_decision_id = ? ORDER BY score DESC",
                (selection_decision_id,),
            ).fetchall()
            e_rows = conn.execute(
                "SELECT * FROM sovereign_model_selection_evidence WHERE selection_decision_id = ?",
                (selection_decision_id,),
            ).fetchall()
            fr_row = conn.execute(
                "SELECT * FROM sovereign_fallback_routes WHERE selection_decision_id = ?",
                (selection_decision_id,),
            ).fetchone()
            ft_rows = (
                conn.execute(
                    "SELECT * FROM sovereign_fallback_route_targets WHERE fallback_route_id = ? ORDER BY position ASC",
                    (str(fr_row["fallback_route_id"]),),
                ).fetchall()
                if fr_row is not None
                else []
            )

        candidates = [
            SelectionCandidateRecord(
                candidate_id=str(cr["candidate_id"]),
                selection_decision_id=str(cr["selection_decision_id"]),
                execution_target_kind=str(cr["execution_target_kind"]),  # type: ignore[arg-type]
                execution_target_id=str(cr["execution_target_id"]),
                runtime_or_provider_id=str(cr["runtime_or_provider_id"]) if cr["runtime_or_provider_id"] else None,
                model_id=str(cr["model_id"]) if cr["model_id"] else None,
                profile_id=str(cr["profile_id"]) if cr["profile_id"] else None,
                eligible=bool(cr["eligible"]),
                score=float(cr["score"]),
                capability_match=str(cr["capability_match"]),  # type: ignore[arg-type]
                context_fit=str(cr["context_fit"]),  # type: ignore[arg-type]
                resource_fit=str(cr["resource_fit"]),  # type: ignore[arg-type]
                provider_fit=str(cr["provider_fit"]),  # type: ignore[arg-type]
                privacy_fit=str(cr["privacy_fit"]),  # type: ignore[arg-type]
                cost_fit=str(cr["cost_fit"]),  # type: ignore[arg-type]
                confidence=str(cr["confidence"]),  # type: ignore[arg-type]
                blocking_reasons=json.loads(str(cr["blocking_reasons_json"])),
                warning_codes=json.loads(str(cr["warning_codes_json"])),
                score_breakdown=json.loads(str(cr["score_breakdown_json"])),
                created_at=str(cr["created_at"]),
            )
            for cr in c_rows
        ]
        evidence = [
            ConfidenceEvidenceRecord(
                evidence_id=str(er["evidence_id"]),
                selection_decision_id=str(er["selection_decision_id"]),
                candidate_id=str(er["candidate_id"]) if er["candidate_id"] else None,
                evidence_type=str(er["evidence_type"]),
                evidence_source=str(er["evidence_source"]),
                confidence=str(er["confidence"]),  # type: ignore[arg-type]
                observed_value=str(er["observed_value"]),
                safe_summary=str(er["safe_summary"]),
                observed_at=str(er["observed_at"]),
                expires_at=str(er["expires_at"]),
            )
            for er in e_rows
        ]
        fallback_route: FallbackRouteRecord | None = None
        if fr_row is not None:
            fallback_route = FallbackRouteRecord(
                fallback_route_id=str(fr_row["fallback_route_id"]),
                selection_decision_id=str(fr_row["selection_decision_id"]),
                route_confidence=str(fr_row["route_confidence"]),  # type: ignore[arg-type]
                route_coverage=str(fr_row["route_coverage"]),
                target_count=int(fr_row["target_count"]),
                uncovered_conditions=json.loads(str(fr_row["uncovered_conditions_json"])),
                status=str(fr_row["status"]),
                revision=int(fr_row["revision"]),
                created_at=str(fr_row["created_at"]),
                updated_at=str(fr_row["updated_at"]),
                targets=[
                    FallbackRouteTargetRecord(
                        fallback_target_id=str(tr["fallback_target_id"]),
                        fallback_route_id=str(tr["fallback_route_id"]),
                        position=int(tr["position"]),
                        candidate_id=str(tr["candidate_id"]),
                        execution_target_kind=str(tr["execution_target_kind"]),  # type: ignore[arg-type]
                        execution_target_id=str(tr["execution_target_id"]),
                        target_display_name=str(tr["target_display_name"]),
                        confidence=str(tr["confidence"]),  # type: ignore[arg-type]
                        triggers=json.loads(str(tr["triggers_json"])),
                        requires_step48_approval=bool(tr["requires_step48_approval"]),
                        privacy_implication=str(tr["privacy_implication"]),
                        cost_implication=str(tr["cost_implication"]),
                    )
                    for tr in ft_rows
                ],
            )
        return ModelSelectionDecisionRecord(
            selection_decision_id=str(row["selection_decision_id"]),
            selection_request_id=str(row["selection_request_id"]),
            scoring_policy_id=str(row["scoring_policy_id"]),
            scoring_policy_version=str(row["scoring_policy_version"]),
            primary_candidate_id=str(row["primary_candidate_id"]) if row["primary_candidate_id"] else None,
            selection_confidence=str(row["selection_confidence"]),  # type: ignore[arg-type]
            decision_state=str(row["decision_state"]),  # type: ignore[arg-type]
            safe_summary=str(row["safe_summary"]),
            warning_codes=json.loads(str(row["warning_codes_json"])),
            expires_at=str(row["expires_at"]),
            revision=int(row["revision"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
            candidates=candidates,
            evidence=evidence,
            fallback_route=fallback_route,
        )

    def update_decision_state(
        self,
        *,
        selection_decision_id: str,
        new_state: SelectionDecisionState,
        expected_revision: int | None = None,
    ) -> ModelSelectionDecisionRecord | None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            if expected_revision is not None:
                cur = conn.execute(
                    """
                    UPDATE sovereign_model_selection_decisions
                    SET decision_state = ?, revision = revision + 1, updated_at = ?
                    WHERE selection_decision_id = ? AND revision = ?
                    """,
                    (new_state, now, selection_decision_id, expected_revision),
                )
            else:
                cur = conn.execute(
                    """
                    UPDATE sovereign_model_selection_decisions
                    SET decision_state = ?, revision = revision + 1, updated_at = ?
                    WHERE selection_decision_id = ?
                    """,
                    (new_state, now, selection_decision_id),
                )
            conn.commit()
            if cur.rowcount == 0:
                return None
        return self.get_decision(selection_decision_id)
