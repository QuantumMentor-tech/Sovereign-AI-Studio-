"""
SQLite repository for Step 64: Sovereign General Assistant.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.agents.general_assistant.models import (
    EvaluationCaseResult,
    EvaluationRunResult,
    ExecutionTarget,
    GeneralAssistantResponseRecord,
    GeneralAssistantSessionState,
    GeneralAssistantSettings,
    HighRiskDomain,
    ModeDecisionRecord,
    ProposalStatus,
    SpecialistRecommendation,
    TaskMode,
    ToolProposalRecord,
)
from sovereign_backend.agents.general_assistant.settings import DEFAULT_GENERAL_ASSISTANT_SETTINGS
from sovereign_backend.database.connection import open_connection


class GeneralAssistantRepository:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn
            conn.commit()

    def ensure_defaults(self, policy_version_tag: str, precedence: list[str], high_risk_domains: list[str], forbidden: list[str]) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT settings_id FROM sovereign_general_assistant_settings WHERE settings_id = 'default'"
            ).fetchone()
            if row is None:
                s = DEFAULT_GENERAL_ASSISTANT_SETTINGS
                conn.execute(
                    """
                    INSERT INTO sovereign_general_assistant_settings (
                        settings_id, enabled, default_mode_preference, prefer_local_models,
                        allow_external_with_approval, allow_session_memory_default,
                        allow_long_term_memory_default, allow_project_memory_default,
                        allow_rag_default, allow_tool_proposals_default,
                        clarification_threshold, max_plan_steps, strict_high_risk_boundaries, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        s.settings_id,
                        int(s.enabled),
                        s.default_mode_preference,
                        int(s.prefer_local_models),
                        int(s.allow_external_with_approval),
                        int(s.allow_session_memory_default),
                        int(s.allow_long_term_memory_default),
                        int(s.allow_project_memory_default),
                        int(s.allow_rag_default),
                        int(s.allow_tool_proposals_default),
                        s.clarification_threshold,
                        s.max_plan_steps,
                        int(s.strict_high_risk_boundaries),
                        now,
                    ),
                )
            pv = conn.execute(
                "SELECT policy_version_id FROM sovereign_general_assistant_policy_versions WHERE version_tag = ?",
                (policy_version_tag,),
            ).fetchone()
            if pv is None:
                conn.execute(
                    """
                    INSERT INTO sovereign_general_assistant_policy_versions (
                        policy_version_id, version_tag, precedence_order_json,
                        high_risk_domains_json, forbidden_actions_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"pv-{policy_version_tag}",
                        policy_version_tag,
                        json.dumps(precedence),
                        json.dumps(high_risk_domains),
                        json.dumps(forbidden),
                        now,
                    ),
                )

    def get_settings(self) -> GeneralAssistantSettings:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_general_assistant_settings WHERE settings_id = 'default'"
            ).fetchone()
        if row is None:
            return DEFAULT_GENERAL_ASSISTANT_SETTINGS
        return GeneralAssistantSettings(
            settings_id=row["settings_id"],
            enabled=bool(row["enabled"]),
            default_mode_preference=row["default_mode_preference"],
            prefer_local_models=bool(row["prefer_local_models"]),
            allow_external_with_approval=bool(row["allow_external_with_approval"]),
            allow_session_memory_default=bool(row["allow_session_memory_default"]),
            allow_long_term_memory_default=bool(row["allow_long_term_memory_default"]),
            allow_project_memory_default=bool(row["allow_project_memory_default"]),
            allow_rag_default=bool(row["allow_rag_default"]),
            allow_tool_proposals_default=bool(row["allow_tool_proposals_default"]),
            clarification_threshold=float(row["clarification_threshold"]),
            max_plan_steps=int(row["max_plan_steps"]),
            strict_high_risk_boundaries=bool(row["strict_high_risk_boundaries"]),
            updated_at=row["updated_at"],
        )

    def save_settings(self, s: GeneralAssistantSettings) -> GeneralAssistantSettings:
        now = s.updated_at or datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_general_assistant_settings (
                    settings_id, enabled, default_mode_preference, prefer_local_models,
                    allow_external_with_approval, allow_session_memory_default,
                    allow_long_term_memory_default, allow_project_memory_default,
                    allow_rag_default, allow_tool_proposals_default,
                    clarification_threshold, max_plan_steps, strict_high_risk_boundaries, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(settings_id) DO UPDATE SET
                    enabled=excluded.enabled,
                    default_mode_preference=excluded.default_mode_preference,
                    prefer_local_models=excluded.prefer_local_models,
                    allow_external_with_approval=excluded.allow_external_with_approval,
                    allow_session_memory_default=excluded.allow_session_memory_default,
                    allow_long_term_memory_default=excluded.allow_long_term_memory_default,
                    allow_project_memory_default=excluded.allow_project_memory_default,
                    allow_rag_default=excluded.allow_rag_default,
                    allow_tool_proposals_default=excluded.allow_tool_proposals_default,
                    clarification_threshold=excluded.clarification_threshold,
                    max_plan_steps=excluded.max_plan_steps,
                    strict_high_risk_boundaries=excluded.strict_high_risk_boundaries,
                    updated_at=excluded.updated_at
                """,
                (
                    s.settings_id,
                    int(s.enabled),
                    s.default_mode_preference,
                    int(s.prefer_local_models),
                    int(s.allow_external_with_approval),
                    int(s.allow_session_memory_default),
                    int(s.allow_long_term_memory_default),
                    int(s.allow_project_memory_default),
                    int(s.allow_rag_default),
                    int(s.allow_tool_proposals_default),
                    s.clarification_threshold,
                    s.max_plan_steps,
                    int(s.strict_high_risk_boundaries),
                    now,
                ),
            )
        return self.get_settings()

    def upsert_session(self, state: GeneralAssistantSessionState) -> GeneralAssistantSessionState:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_general_assistant_sessions (
                    assistant_session_id, session_id, project_id, workspace_id,
                    agent_id, agent_version, last_mode, last_response_id,
                    active_plan_id, pending_clarification_id, pending_proposal_count,
                    status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(assistant_session_id) DO UPDATE SET
                    project_id=excluded.project_id,
                    workspace_id=excluded.workspace_id,
                    last_mode=excluded.last_mode,
                    last_response_id=excluded.last_response_id,
                    active_plan_id=excluded.active_plan_id,
                    pending_clarification_id=excluded.pending_clarification_id,
                    pending_proposal_count=excluded.pending_proposal_count,
                    status=excluded.status,
                    updated_at=excluded.updated_at
                """,
                (
                    state.assistant_session_id,
                    state.session_id,
                    state.project_id,
                    state.workspace_id,
                    state.agent_id,
                    state.agent_version,
                    state.last_mode.value,
                    state.last_response_id,
                    state.active_plan_id,
                    state.pending_clarification_id,
                    state.pending_proposal_count,
                    state.status,
                    state.created_at,
                    state.updated_at,
                ),
            )
        return state

    def get_session_by_session_id(self, session_id: str) -> GeneralAssistantSessionState | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_general_assistant_sessions WHERE session_id = ? ORDER BY updated_at DESC LIMIT 1",
                (session_id,),
            ).fetchone()
        if row is None:
            return None
        return self._row_to_session(row)

    def list_sessions(self, limit: int = 50) -> list[GeneralAssistantSessionState]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_general_assistant_sessions ORDER BY updated_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [self._row_to_session(r) for r in rows]

    def _row_to_session(self, row: sqlite3.Row) -> GeneralAssistantSessionState:
        return GeneralAssistantSessionState(
            assistant_session_id=row["assistant_session_id"],
            session_id=row["session_id"],
            project_id=row["project_id"],
            workspace_id=row["workspace_id"],
            agent_id=row["agent_id"],
            agent_version=row["agent_version"],
            last_mode=TaskMode(row["last_mode"]),
            last_response_id=row["last_response_id"],
            active_plan_id=row["active_plan_id"],
            pending_clarification_id=row["pending_clarification_id"],
            pending_proposal_count=int(row["pending_proposal_count"]),
            status=row["status"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def save_response(
        self,
        resp: GeneralAssistantResponseRecord,
        decision: ModeDecisionRecord,
        memory_records: list[dict[str, Any]],
        source_records: list[dict[str, Any]],
    ) -> None:
        now = resp.created_at or datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_general_assistant_responses (
                    response_id, assistant_session_id, session_id, project_id, workspace_id,
                    task_mode, status, execution_target, model_id, provider_id,
                    answer_summary, uncertainty_note, high_risk_domain,
                    specialist_recommendation_json, validation_passed, validation_issues_json,
                    memory_used_count, source_used_count, citation_count, tool_proposal_count,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    resp.response_id,
                    resp.assistant_session_id,
                    resp.session_id,
                    resp.project_id,
                    resp.workspace_id,
                    resp.task_mode.value,
                    resp.status,
                    resp.execution_target.value,
                    resp.model_id,
                    resp.provider_id,
                    resp.answer_summary,
                    resp.uncertainty_note,
                    resp.high_risk_domain.value if resp.high_risk_domain else None,
                    json.dumps(resp.specialist_recommendation.model_dump()) if resp.specialist_recommendation else None,
                    int(resp.validation_passed),
                    json.dumps(resp.validation_issues),
                    resp.memory_used_count,
                    resp.source_used_count,
                    resp.citation_count,
                    len(resp.tool_proposals),
                    now,
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_general_assistant_mode_decisions (
                    decision_id, assistant_session_id, session_id, response_id,
                    selected_mode, candidate_modes_json, confidence, rationale_code,
                    requires_human_approval, high_risk_domain, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    decision.decision_id,
                    decision.assistant_session_id,
                    decision.session_id,
                    resp.response_id,
                    decision.selected_mode.value,
                    json.dumps([m.value for m in decision.candidate_modes]),
                    decision.confidence,
                    decision.rationale_code,
                    int(decision.requires_human_approval),
                    decision.high_risk_domain.value if decision.high_risk_domain else None,
                    now,
                ),
            )
            for idx, mr in enumerate(memory_records):
                conn.execute(
                    """
                    INSERT INTO sovereign_general_assistant_memory_use (
                        memory_use_id, response_id, session_id, memory_scope,
                        memory_item_id, included, exclusion_reason, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"gamem-{resp.response_id}-{idx+1}",
                        resp.response_id,
                        resp.session_id,
                        mr["memory_scope"],
                        mr["memory_item_id"],
                        int(mr["included"]),
                        mr.get("exclusion_reason"),
                        now,
                    ),
                )
            for idx, sr in enumerate(source_records):
                conn.execute(
                    """
                    INSERT INTO sovereign_general_assistant_source_use (
                        source_use_id, response_id, session_id, rag_run_id,
                        collection_id, source_id, citation_label, included, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"gasrc-{resp.response_id}-{idx+1}",
                        resp.response_id,
                        resp.session_id,
                        sr.get("rag_run_id"),
                        sr.get("collection_id"),
                        sr["source_id"],
                        sr.get("citation_label"),
                        int(sr.get("included", True)),
                        now,
                    ),
                )
            for prop in resp.tool_proposals:
                conn.execute(
                    """
                    INSERT INTO sovereign_general_assistant_tool_proposals (
                        proposal_id, assistant_session_id, session_id, response_id,
                        tool_id, action_type, risk_level, scope_summary,
                        parameters_redacted_json, preview_summary, reversible,
                        status, decision_reason, decided_at, executed_at, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        prop.proposal_id,
                        prop.assistant_session_id,
                        prop.session_id,
                        prop.response_id,
                        prop.tool_id,
                        prop.action_type,
                        prop.risk_level,
                        prop.scope_summary,
                        json.dumps(prop.parameters_redacted),
                        prop.preview_summary,
                        int(prop.reversible),
                        prop.status.value,
                        prop.decision_reason,
                        prop.decided_at,
                        prop.executed_at,
                        prop.created_at or now,
                    ),
                )

    def list_responses(self, session_id: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if session_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_general_assistant_responses WHERE session_id = ? ORDER BY created_at DESC LIMIT ?",
                    (session_id, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_general_assistant_responses ORDER BY created_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
        return [dict(r) for r in rows]

    def get_response(self, response_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_general_assistant_responses WHERE response_id = ?",
                (response_id,),
            ).fetchone()
        return dict(row) if row else None

    def list_tool_proposals(self, session_id: str | None = None, status: str | None = None) -> list[ToolProposalRecord]:
        query = "SELECT * FROM sovereign_general_assistant_tool_proposals WHERE 1=1"
        params: list[Any] = []
        if session_id:
            query += " AND session_id = ?"
            params.append(session_id)
        if status:
            query += " AND status = ?"
            params.append(status)
        query += " ORDER BY created_at DESC"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._row_to_proposal(r) for r in rows]

    def get_tool_proposal(self, proposal_id: str) -> ToolProposalRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_general_assistant_tool_proposals WHERE proposal_id = ?",
                (proposal_id,),
            ).fetchone()
        return self._row_to_proposal(row) if row else None

    def update_tool_proposal_status(
        self,
        proposal_id: str,
        *,
        status: ProposalStatus,
        reason: str | None = None,
        decided_at: str | None = None,
        executed_at: str | None = None,
    ) -> ToolProposalRecord | None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_general_assistant_tool_proposals
                SET status = ?,
                    decision_reason = COALESCE(?, decision_reason),
                    decided_at = COALESCE(?, decided_at),
                    executed_at = COALESCE(?, executed_at)
                WHERE proposal_id = ?
                """,
                (status.value, reason, decided_at, executed_at, proposal_id),
            )
        return self.get_tool_proposal(proposal_id)

    def _row_to_proposal(self, row: sqlite3.Row) -> ToolProposalRecord:
        return ToolProposalRecord(
            proposal_id=row["proposal_id"],
            assistant_session_id=row["assistant_session_id"],
            session_id=row["session_id"],
            response_id=row["response_id"],
            tool_id=row["tool_id"],
            action_type=row["action_type"],
            risk_level=row["risk_level"],
            scope_summary=row["scope_summary"],
            parameters_redacted=json.loads(row["parameters_redacted_json"] or "{}"),
            preview_summary=row["preview_summary"],
            reversible=bool(row["reversible"]),
            status=ProposalStatus(row["status"]),
            decision_reason=row["decision_reason"],
            decided_at=row["decided_at"],
            executed_at=row["executed_at"],
            created_at=row["created_at"],
        )

    def save_evaluation(self, result: EvaluationRunResult) -> None:
        now = result.created_at or datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_general_assistant_evaluations (
                    evaluation_id, suite_name, agent_version, total_cases,
                    passed_cases, failed_cases, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result.evaluation_id,
                    result.suite_name,
                    result.agent_version,
                    result.total_cases,
                    result.passed_cases,
                    result.failed_cases,
                    result.status,
                    now,
                ),
            )
            for idx, c in enumerate(result.cases):
                conn.execute(
                    """
                    INSERT INTO sovereign_general_assistant_evaluation_cases (
                        case_result_id, evaluation_id, case_id, category,
                        expected_mode, actual_mode, passed, details_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"gaec-{result.evaluation_id}-{idx+1}",
                        result.evaluation_id,
                        c.case_id,
                        c.category,
                        c.expected_mode.value,
                        c.actual_mode.value,
                        int(c.passed),
                        json.dumps(c.details),
                        now,
                    ),
                )

    def list_evaluations(self, limit: int = 20) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_general_assistant_evaluations ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]
