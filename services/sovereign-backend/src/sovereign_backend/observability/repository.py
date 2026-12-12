"""
SQLite repository for Step 50: Task History, Observability, and Decision Tracing.
Append-only for events, decision traces, transitions, and audit logs.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from sovereign_backend.observability.models import (
    DecisionFactorRecord,
    DecisionTraceRecord,
    DiagnosticExportRecord,
    ObservabilityEventRecord,
    PerformanceMetricRecord,
    RetentionPolicyRecord,
    RetentionRunRecord,
    SecurityAuditEventRecord,
    StateTransitionRecord,
    TraceRootRecord,
    TraceSpanRecord,
    utc_now_iso,
)


class ObservabilityRepository:
    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # ── Trace Roots ──────────────────────────────────────────────────────────

    def create_trace_root(self, root: TraceRootRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_trace_roots (
                    trace_id, task_request_id, project_id, workspace_id, safe_title,
                    intent_category, route_type, status, first_event_at, last_event_at,
                    event_count, span_count, warning_count, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    root.trace_id, root.task_request_id, root.project_id, root.workspace_id,
                    root.safe_title, root.intent_category, root.route_type, root.status,
                    root.first_event_at, root.last_event_at, root.event_count, root.span_count,
                    root.warning_count, root.revision, root.created_at, root.updated_at,
                ),
            )
            conn.commit()

    def get_trace_root(self, trace_id: str) -> TraceRootRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_trace_roots WHERE trace_id = ?",
                (trace_id,),
            ).fetchone()
            return self._row_to_root(row) if row else None

    def get_trace_by_task(self, task_request_id: str) -> TraceRootRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_trace_roots WHERE task_request_id = ? ORDER BY created_at DESC LIMIT 1",
                (task_request_id,),
            ).fetchone()
            return self._row_to_root(row) if row else None

    def list_task_history(
        self,
        *,
        project_id: str | None = None,
        workspace_id: str | None = None,
        status: str | None = None,
        intent_category: str | None = None,
        route_type: str | None = None,
        limit: int = 25,
        offset: int = 0,
    ) -> list[TraceRootRecord]:
        clauses: list[str] = []
        params: list[Any] = []
        if project_id:
            clauses.append("project_id = ?")
            params.append(project_id)
        if workspace_id:
            clauses.append("workspace_id = ?")
            params.append(workspace_id)
        if status:
            clauses.append("status = ?")
            params.append(status)
        if intent_category:
            clauses.append("intent_category = ?")
            params.append(intent_category)
        if route_type:
            clauses.append("route_type = ?")
            params.append(route_type)

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT * FROM sovereign_trace_roots {where} ORDER BY last_event_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [self._row_to_root(r) for r in rows]

    # ── Spans ────────────────────────────────────────────────────────────────

    def create_span(self, span: TraceSpanRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_trace_spans (
                    span_id, trace_id, parent_span_id, span_kind, entity_kind,
                    entity_id, state, started_at, completed_at, duration_ms, failure_code, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    span.span_id, span.trace_id, span.parent_span_id, span.span_kind,
                    span.entity_kind, span.entity_id, span.state, span.started_at,
                    span.completed_at, span.duration_ms, span.failure_code, span.created_at,
                ),
            )
            conn.execute(
                "UPDATE sovereign_trace_roots SET span_count = span_count + 1, updated_at = ? WHERE trace_id = ?",
                (utc_now_iso(), span.trace_id),
            )
            conn.commit()

    def finish_span(
        self,
        span_id: str,
        *,
        state: str,
        completed_at: str,
        duration_ms: int,
        failure_code: str | None = None,
    ) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_trace_spans
                SET state = ?, completed_at = ?, duration_ms = ?, failure_code = ?
                WHERE span_id = ?
                """,
                (state, completed_at, duration_ms, failure_code, span_id),
            )
            conn.commit()

    def list_spans(self, trace_id: str) -> list[TraceSpanRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_trace_spans WHERE trace_id = ? ORDER BY started_at ASC",
                (trace_id,),
            ).fetchall()
            return [
                TraceSpanRecord(
                    span_id=r["span_id"],
                    trace_id=r["trace_id"],
                    parent_span_id=r["parent_span_id"],
                    span_kind=r["span_kind"],
                    entity_kind=r["entity_kind"],
                    entity_id=r["entity_id"],
                    state=r["state"],
                    started_at=r["started_at"],
                    completed_at=r["completed_at"],
                    duration_ms=r["duration_ms"],
                    failure_code=r["failure_code"],
                    created_at=r["created_at"],
                )
                for r in rows
            ]

    # ── Append-Only Events ───────────────────────────────────────────────────

    def append_event(self, event: ObservabilityEventRecord) -> None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(MAX(sequence_number), 0) AS max_seq FROM sovereign_observability_events WHERE trace_id = ?",
                (event.trace_id,),
            ).fetchone()
            next_seq = (row["max_seq"] if row else 0) + 1
            event.sequence_number = next_seq
            conn.execute(
                """
                INSERT INTO sovereign_observability_events (
                    event_id, trace_id, span_id, parent_span_id, correlation_id,
                    causation_event_id, event_category, event_type, severity,
                    entity_kind, entity_id, safe_summary, safe_attributes_json,
                    occurred_at, recorded_at, sequence_number, schema_version
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_id, event.trace_id, event.span_id, event.parent_span_id,
                    event.correlation_id, event.causation_event_id, event.event_category,
                    event.event_type, event.severity, event.entity_kind, event.entity_id,
                    event.safe_summary, event.safe_attributes_json, event.occurred_at,
                    event.recorded_at, next_seq, event.schema_version,
                ),
            )
            warn_inc = 1 if event.severity in {"warning", "error", "critical"} else 0
            conn.execute(
                """
                UPDATE sovereign_trace_roots
                SET event_count = event_count + 1,
                    warning_count = warning_count + ?,
                    last_event_at = ?,
                    updated_at = ?
                WHERE trace_id = ?
                """,
                (warn_inc, event.occurred_at, event.recorded_at, event.trace_id),
            )
            conn.commit()

    def list_events(self, trace_id: str, *, limit: int = 100) -> list[ObservabilityEventRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_observability_events WHERE trace_id = ? ORDER BY sequence_number ASC LIMIT ?",
                (trace_id, limit),
            ).fetchall()
            return [
                ObservabilityEventRecord(
                    event_id=r["event_id"],
                    trace_id=r["trace_id"],
                    span_id=r["span_id"],
                    parent_span_id=r["parent_span_id"],
                    correlation_id=r["correlation_id"],
                    causation_event_id=r["causation_event_id"],
                    event_category=r["event_category"],
                    event_type=r["event_type"],
                    severity=r["severity"],
                    entity_kind=r["entity_kind"],
                    entity_id=r["entity_id"],
                    safe_summary=r["safe_summary"],
                    safe_attributes_json=r["safe_attributes_json"],
                    occurred_at=r["occurred_at"],
                    recorded_at=r["recorded_at"],
                    sequence_number=r["sequence_number"],
                    schema_version=r["schema_version"],
                )
                for r in rows
            ]

    # ── Decision Traces ──────────────────────────────────────────────────────

    def add_decision_trace(self, dt: DecisionTraceRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_decision_traces (
                    decision_trace_id, trace_id, decision_type, decision_entity_id,
                    policy_versions_json, decision_result, safe_summary,
                    human_action_required, superseded, expired, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    dt.decision_trace_id, dt.trace_id, dt.decision_type, dt.decision_entity_id,
                    dt.policy_versions_json, dt.decision_result, dt.safe_summary,
                    1 if dt.human_action_required else 0,
                    1 if dt.superseded else 0,
                    1 if dt.expired else 0,
                    dt.created_at,
                ),
            )
            for f in dt.factors:
                conn.execute(
                    """
                    INSERT INTO sovereign_decision_factors (
                        factor_id, decision_trace_id, trace_id, factor_category,
                        safe_description, result, weight, hard_constraint, evidence_confidence
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f.factor_id, dt.decision_trace_id, dt.trace_id, f.factor_category,
                        f.safe_description, f.result, f.weight,
                        1 if f.hard_constraint else 0, f.evidence_confidence,
                    ),
                )
            conn.commit()

    def list_decision_traces(self, trace_id: str) -> list[DecisionTraceRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_decision_traces WHERE trace_id = ? ORDER BY created_at ASC",
                (trace_id,),
            ).fetchall()
            out: list[DecisionTraceRecord] = []
            for r in rows:
                f_rows = conn.execute(
                    "SELECT * FROM sovereign_decision_factors WHERE decision_trace_id = ?",
                    (r["decision_trace_id"],),
                ).fetchall()
                factors = [
                    DecisionFactorRecord(
                        factor_id=fr["factor_id"],
                        decision_trace_id=fr["decision_trace_id"],
                        trace_id=fr["trace_id"],
                        factor_category=fr["factor_category"],
                        safe_description=fr["safe_description"],
                        result=fr["result"],
                        weight=fr["weight"],
                        hard_constraint=bool(fr["hard_constraint"]),
                        evidence_confidence=fr["evidence_confidence"],
                    )
                    for fr in f_rows
                ]
                out.append(
                    DecisionTraceRecord(
                        decision_trace_id=r["decision_trace_id"],
                        trace_id=r["trace_id"],
                        decision_type=r["decision_type"],
                        decision_entity_id=r["decision_entity_id"],
                        policy_versions_json=r["policy_versions_json"],
                        decision_result=r["decision_result"],
                        safe_summary=r["safe_summary"],
                        human_action_required=bool(r["human_action_required"]),
                        superseded=bool(r["superseded"]),
                        expired=bool(r["expired"]),
                        created_at=r["created_at"],
                        factors=factors,
                    )
                )
            return out

    # ── State Transitions ────────────────────────────────────────────────────

    def append_state_transition(self, tr: StateTransitionRecord) -> None:
        with self._connect() as conn:
            last = conn.execute(
                """
                SELECT to_state, sequence_number FROM sovereign_state_transitions
                WHERE entity_kind = ? AND entity_id = ?
                ORDER BY sequence_number DESC LIMIT 1
                """,
                (tr.entity_kind, tr.entity_id),
            ).fetchone()
            if last is not None:
                if last["to_state"] == tr.to_state and last["to_state"] == tr.from_state:
                    raise ValueError("Duplicate state transition rejected.")
                if last["to_state"] != tr.from_state:
                    raise ValueError(
                        f"Stale state transition: expected from_state='{last['to_state']}', got '{tr.from_state}'."
                    )
                tr.sequence_number = int(last["sequence_number"]) + 1
            else:
                tr.sequence_number = 1

            conn.execute(
                """
                INSERT INTO sovereign_state_transitions (
                    transition_id, trace_id, entity_kind, entity_id, from_state,
                    to_state, transition_reason_code, actor_kind, occurred_at, sequence_number
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tr.transition_id, tr.trace_id, tr.entity_kind, tr.entity_id,
                    tr.from_state, tr.to_state, tr.transition_reason_code,
                    tr.actor_kind, tr.occurred_at, tr.sequence_number,
                ),
            )
            conn.commit()

    def list_state_transitions(self, trace_id: str) -> list[StateTransitionRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_state_transitions WHERE trace_id = ? ORDER BY occurred_at ASC, sequence_number ASC",
                (trace_id,),
            ).fetchall()
            return [
                StateTransitionRecord(
                    transition_id=r["transition_id"],
                    trace_id=r["trace_id"],
                    entity_kind=r["entity_kind"],
                    entity_id=r["entity_id"],
                    from_state=r["from_state"],
                    to_state=r["to_state"],
                    transition_reason_code=r["transition_reason_code"],
                    actor_kind=r["actor_kind"],
                    occurred_at=r["occurred_at"],
                    sequence_number=r["sequence_number"],
                )
                for r in rows
            ]

    # ── Performance Metrics ──────────────────────────────────────────────────

    def record_metric(self, metric: PerformanceMetricRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_local_performance_metrics (
                    performance_metric_id, trace_id, span_id, metric_name,
                    metric_value, metric_unit, confidence, recorded_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    metric.performance_metric_id, metric.trace_id, metric.span_id,
                    metric.metric_name, metric.metric_value, metric.metric_unit,
                    metric.confidence, metric.recorded_at, metric.expires_at,
                ),
            )
            conn.commit()

    def list_metrics(self, *, metric_name: str | None = None, limit: int = 200) -> list[PerformanceMetricRecord]:
        with self._connect() as conn:
            if metric_name:
                rows = conn.execute(
                    "SELECT * FROM sovereign_local_performance_metrics WHERE metric_name = ? ORDER BY recorded_at DESC LIMIT ?",
                    (metric_name, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_local_performance_metrics ORDER BY recorded_at DESC LIMIT ?",
                    (limit,),
                ).fetchall()
            return [
                PerformanceMetricRecord(
                    performance_metric_id=r["performance_metric_id"],
                    trace_id=r["trace_id"],
                    span_id=r["span_id"],
                    metric_name=r["metric_name"],
                    metric_value=r["metric_value"],
                    metric_unit=r["metric_unit"],
                    confidence=r["confidence"],
                    recorded_at=r["recorded_at"],
                    expires_at=r["expires_at"],
                )
                for r in rows
            ]

    # ── Security Audit Events ────────────────────────────────────────────────

    def append_audit_event(self, ev: SecurityAuditEventRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_security_audit_events (
                    audit_event_id, trace_id, action_kind, actor_kind,
                    entity_kind, entity_id, outcome, safe_reason_code, occurred_at, recorded_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ev.audit_event_id, ev.trace_id, ev.action_kind, ev.actor_kind,
                    ev.entity_kind, ev.entity_id, ev.outcome, ev.safe_reason_code,
                    ev.occurred_at, ev.recorded_at,
                ),
            )
            conn.commit()

    def list_audit_events(self, *, limit: int = 50) -> list[SecurityAuditEventRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_security_audit_events ORDER BY occurred_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [
                SecurityAuditEventRecord(
                    audit_event_id=r["audit_event_id"],
                    trace_id=r["trace_id"],
                    action_kind=r["action_kind"],
                    actor_kind=r["actor_kind"],
                    entity_kind=r["entity_kind"],
                    entity_id=r["entity_id"],
                    outcome=r["outcome"],
                    safe_reason_code=r["safe_reason_code"],
                    occurred_at=r["occurred_at"],
                    recorded_at=r["recorded_at"],
                )
                for r in rows
            ]

    # ── Retention & Diagnostic Exports ───────────────────────────────────────

    def get_retention_policy(self) -> RetentionPolicyRecord:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_retention_policies WHERE policy_id = 'default'"
            ).fetchone()
            if row:
                return RetentionPolicyRecord(
                    policy_id=row["policy_id"],
                    task_history_days=row["task_history_days"],
                    security_audit_days=row["security_audit_days"],
                    performance_metrics_days=row["performance_metrics_days"],
                    completed_events_days=row["completed_events_days"],
                    failed_events_days=row["failed_events_days"],
                    updated_at=row["updated_at"],
                )
            now = utc_now_iso()
            default = RetentionPolicyRecord(
                policy_id="default",
                task_history_days=90,
                security_audit_days=180,
                performance_metrics_days=30,
                completed_events_days=90,
                failed_events_days=180,
                updated_at=now,
            )
            self.upsert_retention_policy(default)
            return default

    def upsert_retention_policy(self, policy: RetentionPolicyRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_retention_policies (
                    policy_id, task_history_days, security_audit_days, performance_metrics_days,
                    completed_events_days, failed_events_days, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(policy_id) DO UPDATE SET
                    task_history_days = excluded.task_history_days,
                    security_audit_days = excluded.security_audit_days,
                    performance_metrics_days = excluded.performance_metrics_days,
                    completed_events_days = excluded.completed_events_days,
                    failed_events_days = excluded.failed_events_days,
                    updated_at = excluded.updated_at
                """,
                (
                    policy.policy_id, policy.task_history_days, policy.security_audit_days,
                    policy.performance_metrics_days, policy.completed_events_days,
                    policy.failed_events_days, policy.updated_at,
                ),
            )
            conn.commit()

    def prune_expired(
        self,
        *,
        run_id: str,
        trace_cutoff_iso: str,
        metric_cutoff_iso: str,
        batch_size: int = 500,
    ) -> RetentionRunRecord:
        started = utc_now_iso()
        with self._connect() as conn:
            active_count_row = conn.execute(
                "SELECT COUNT(*) AS cnt FROM sovereign_trace_roots WHERE status IN ('queued', 'running', 'paused-for-human', 'pending')"
            ).fetchone()
            preserved_active = int(active_count_row["cnt"]) if active_count_row else 0

            eligible_traces = conn.execute(
                """
                SELECT trace_id FROM sovereign_trace_roots
                WHERE last_event_at < ? AND status NOT IN ('queued', 'running', 'paused-for-human', 'pending')
                LIMIT ?
                """,
                (trace_cutoff_iso, batch_size),
            ).fetchall()
            trace_ids = [r["trace_id"] for r in eligible_traces]
            del_events = 0
            del_traces = 0
            if trace_ids:
                ph = ",".join("?" for _ in trace_ids)
                del_events = conn.execute(
                    f"DELETE FROM sovereign_observability_events WHERE trace_id IN ({ph})",
                    trace_ids,
                ).rowcount or 0
                conn.execute(
                    f"DELETE FROM sovereign_decision_factors WHERE trace_id IN ({ph})",
                    trace_ids,
                )
                conn.execute(
                    f"DELETE FROM sovereign_decision_traces WHERE trace_id IN ({ph})",
                    trace_ids,
                )
                conn.execute(
                    f"DELETE FROM sovereign_state_transitions WHERE trace_id IN ({ph})",
                    trace_ids,
                )
                conn.execute(
                    f"DELETE FROM sovereign_trace_spans WHERE trace_id IN ({ph})",
                    trace_ids,
                )
                del_traces = conn.execute(
                    f"DELETE FROM sovereign_trace_roots WHERE trace_id IN ({ph})",
                    trace_ids,
                ).rowcount or 0

            del_metrics = conn.execute(
                "DELETE FROM sovereign_local_performance_metrics WHERE recorded_at < ?",
                (metric_cutoff_iso,),
            ).rowcount or 0

            completed = utc_now_iso()
            rec = RetentionRunRecord(
                retention_run_id=run_id,
                status="completed",
                deleted_trace_count=del_traces,
                deleted_event_count=del_events,
                deleted_metric_count=del_metrics,
                preserved_active_count=preserved_active,
                started_at=started,
                completed_at=completed,
            )
            conn.execute(
                """
                INSERT INTO sovereign_retention_runs (
                    retention_run_id, status, deleted_trace_count, deleted_event_count,
                    deleted_metric_count, preserved_active_count, started_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec.retention_run_id, rec.status, rec.deleted_trace_count,
                    rec.deleted_event_count, rec.deleted_metric_count,
                    rec.preserved_active_count, rec.started_at, rec.completed_at,
                ),
            )
            conn.commit()
            return rec

    def record_diagnostic_export(self, exp: DiagnosticExportRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_diagnostic_exports (
                    export_id, format_version, file_extension, included_sections_json,
                    manifest_sha256, record_count, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    exp.export_id, exp.format_version, exp.file_extension,
                    exp.included_sections_json, exp.manifest_sha256,
                    exp.record_count, exp.created_at,
                ),
            )
            conn.commit()

    def list_diagnostic_exports(self, *, limit: int = 50) -> list[DiagnosticExportRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_diagnostic_exports ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [
                DiagnosticExportRecord(
                    export_id=r["export_id"],
                    format_version=r["format_version"],
                    file_extension=r["file_extension"],
                    included_sections_json=r["included_sections_json"],
                    manifest_sha256=r["manifest_sha256"],
                    record_count=r["record_count"],
                    created_at=r["created_at"],
                )
                for r in rows
            ]

    @staticmethod
    def _row_to_root(r: sqlite3.Row) -> TraceRootRecord:
        return TraceRootRecord(
            trace_id=r["trace_id"],
            task_request_id=r["task_request_id"],
            project_id=r["project_id"],
            workspace_id=r["workspace_id"],
            safe_title=r["safe_title"],
            intent_category=r["intent_category"],
            route_type=r["route_type"],
            status=r["status"],
            first_event_at=r["first_event_at"],
            last_event_at=r["last_event_at"],
            event_count=r["event_count"],
            span_count=r["span_count"],
            warning_count=r["warning_count"],
            revision=r["revision"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )
