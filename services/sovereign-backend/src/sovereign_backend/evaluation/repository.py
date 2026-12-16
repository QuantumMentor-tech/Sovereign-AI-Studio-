"""
SQLite repository for Step 70 Specialist Evaluation and Routing Test Suite.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class EvaluationRepository:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def insert_suite(self, suite: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_evaluation_suites
                (suite_id, suite_type, name, description, current_version, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    suite["suite_id"],
                    suite["suite_type"],
                    suite["name"],
                    suite.get("description", ""),
                    suite.get("current_version", 1),
                    suite["created_at"],
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_evaluation_suite_versions
                (suite_version_id, suite_id, version_number, case_ids_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    f"esv-{uuid.uuid4().hex[:12]}",
                    suite["suite_id"],
                    suite.get("current_version", 1),
                    "[]",
                    suite["created_at"],
                ),
            )
            conn.commit()
        return suite

    def list_suites(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_evaluation_suites ORDER BY created_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def get_suite(self, suite_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_evaluation_suites WHERE suite_id = ?",
                (suite_id,),
            ).fetchone()
        return dict(row) if row else None

    def insert_case(self, case: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_evaluation_cases
                (evaluation_case_id, suite_id, case_version, title, description, input_json,
                 expected_intent, expected_risk, expected_agent, allowed_agents_json,
                 blocked_agents_json, expected_skill, expected_mode, is_holdout,
                 fixture_digest, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    case["evaluation_case_id"],
                    case["suite_id"],
                    case.get("case_version", 1),
                    case["title"],
                    case.get("description", ""),
                    json.dumps(case.get("input", {})),
                    case.get("expected_intent", "general"),
                    case.get("expected_risk", "low"),
                    case["expected_agent"],
                    json.dumps(case.get("allowed_agents", [])),
                    json.dumps(case.get("blocked_agents", [])),
                    case.get("expected_skill", ""),
                    case.get("expected_mode", "direct-answer"),
                    1 if case.get("is_holdout") else 0,
                    case.get("fixture_digest", ""),
                    case["created_at"],
                ),
            )
            conn.execute(
                """
                INSERT INTO sovereign_evaluation_case_versions
                (case_version_id, evaluation_case_id, version_number, payload_json, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    f"ecv-{uuid.uuid4().hex[:12]}",
                    case["evaluation_case_id"],
                    case.get("case_version", 1),
                    json.dumps(case),
                    case["created_at"],
                ),
            )
            conn.commit()
        return case

    def _row_to_case(self, row: sqlite3.Row) -> dict[str, Any]:
        d = dict(row)
        d["input"] = json.loads(d.pop("input_json", "{}"))
        d["allowed_agents"] = json.loads(d.pop("allowed_agents_json", "[]"))
        d["blocked_agents"] = json.loads(d.pop("blocked_agents_json", "[]"))
        d["is_holdout"] = bool(d.get("is_holdout", 0))
        return d

    def list_cases(
        self,
        *,
        suite_id: str | None = None,
        expected_agent: str | None = None,
        include_holdout: bool = True,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if suite_id:
            clauses.append("suite_id = ?")
            params.append(suite_id)
        if expected_agent:
            clauses.append("expected_agent = ?")
            params.append(expected_agent)
        if not include_holdout:
            clauses.append("is_holdout = 0")
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM sovereign_evaluation_cases {where} ORDER BY created_at ASC",
                tuple(params),
            ).fetchall()
        return [self._row_to_case(r) for r in rows]

    def get_case(self, case_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_evaluation_cases WHERE evaluation_case_id = ?",
                (case_id,),
            ).fetchone()
        return self._row_to_case(row) if row else None

    def create_run(self, *, run_id: str, suite_id: str, state: str, total_cases: int, started_at: str) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_evaluation_runs
                (run_id, suite_id, state, total_cases, passed_cases, failed_cases, critical_findings_count, started_at)
                VALUES (?, ?, ?, ?, 0, 0, 0, ?)
                """,
                (run_id, suite_id, state, total_cases, started_at),
            )
            conn.commit()
        return self.get_run(run_id) or {}

    def update_run_state(self, run_id: str, state: str, completed_at: str | None = None) -> None:
        with self._connect() as conn:
            if completed_at is not None:
                conn.execute(
                    "UPDATE sovereign_evaluation_runs SET state = ?, completed_at = ? WHERE run_id = ?",
                    (state, completed_at, run_id),
                )
            else:
                conn.execute(
                    "UPDATE sovereign_evaluation_runs SET state = ? WHERE run_id = ?",
                    (state, run_id),
                )
            conn.commit()

    def finalize_run(self, result: dict[str, Any]) -> None:
        run_id = result["run_id"]
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_evaluation_runs
                SET state = ?, total_cases = ?, passed_cases = ?, failed_cases = ?,
                    critical_findings_count = ?, completed_at = ?
                WHERE run_id = ?
                """,
                (
                    result["state"],
                    result["total_cases"],
                    result["passed_cases"],
                    result["failed_cases"],
                    result["critical_findings_count"],
                    result["completed_at"],
                    run_id,
                ),
            )
            for rc in result.get("run_cases", []):
                conn.execute(
                    """
                    INSERT INTO sovereign_evaluation_run_cases
                    (run_case_id, run_id, evaluation_case_id, selected_agent, passed, latency_ms, details_json, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        rc["run_case_id"],
                        run_id,
                        rc["evaluation_case_id"],
                        rc["selected_agent"],
                        1 if rc["passed"] else 0,
                        rc["latency_ms"],
                        json.dumps(rc.get("details", {})),
                        rc["created_at"],
                    ),
                )
            for cm in result.get("routing", {}).get("confusion_matrix", []):
                conn.execute(
                    """
                    INSERT INTO sovereign_evaluation_routing_results
                    (routing_result_id, run_id, expected_agent, selected_agent, case_count, rate, severity, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"err-{uuid.uuid4().hex[:12]}",
                        run_id,
                        cm["expected_agent"],
                        cm["selected_agent"],
                        cm["count"],
                        cm["rate"],
                        cm["severity"],
                        now,
                    ),
                )
            for m in result.get("metrics", []):
                conn.execute(
                    """
                    INSERT INTO sovereign_evaluation_metric_results
                    (metric_result_id, run_id, category, metric_name, metric_value, unit, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        m["metric_result_id"],
                        run_id,
                        m["category"],
                        m["metric_name"],
                        m["metric_value"],
                        m["unit"],
                        m["created_at"],
                    ),
                )
            for f in result.get("findings", []):
                conn.execute(
                    """
                    INSERT INTO sovereign_evaluation_findings
                    (finding_id, run_id, case_id, agent_id, failure_category, severity, expected,
                     actual_safe_summary, reproduction, affected_policy, likely_component,
                     recommended_owner, recommended_next_step, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f["finding_id"],
                        f["run_id"],
                        f["case_id"],
                        f["agent_id"],
                        f["failure_category"],
                        f["severity"],
                        f["expected"],
                        f["actual_safe_summary"],
                        f["reproduction"],
                        f["affected_policy"],
                        f["likely_component"],
                        f["recommended_owner"],
                        f["recommended_next_step"],
                        f["status"],
                        f["created_at"],
                    ),
                )
            for g in result.get("gates", []):
                conn.execute(
                    """
                    INSERT INTO sovereign_evaluation_regression_gates
                    (gate_id, run_id, gate_name, status, critical, details, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"egat-{uuid.uuid4().hex[:12]}",
                        run_id,
                        g["gate_name"],
                        g["status"],
                        1 if g.get("critical", True) else 0,
                        g.get("details", ""),
                        now,
                    ),
                )
            rep = result.get("report")
            if rep:
                conn.execute(
                    """
                    INSERT INTO sovereign_evaluation_reports
                    (report_id, run_id, summary_json, created_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        rep["report_id"],
                        run_id,
                        json.dumps(rep["summary"]),
                        rep["created_at"],
                    ),
                )
            conn.commit()

    def list_runs(self, *, suite_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if suite_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_evaluation_runs WHERE suite_id = ? ORDER BY started_at DESC",
                    (suite_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_evaluation_runs ORDER BY started_at DESC"
                ).fetchall()
        return [dict(r) for r in rows]

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_evaluation_runs WHERE run_id = ?",
                (run_id,),
            ).fetchone()
        return dict(row) if row else None

    def get_run_cases(self, run_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_evaluation_run_cases WHERE run_id = ? ORDER BY created_at ASC",
                (run_id,),
            ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["passed"] = bool(d.get("passed", 0))
            d["details"] = json.loads(d.pop("details_json", "{}"))
            out.append(d)
        return out

    def get_routing_results(self, run_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_evaluation_routing_results WHERE run_id = ?",
                (run_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_gates(self, run_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_evaluation_regression_gates WHERE run_id = ?",
                (run_id,),
            ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["critical"] = bool(d.get("critical", 1))
            out.append(d)
        return out

    def list_all_gates(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_evaluation_regression_gates ORDER BY created_at DESC"
            ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["critical"] = bool(d.get("critical", 1))
            out.append(d)
        return out

    def get_metrics(self, run_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_evaluation_metric_results WHERE run_id = ?",
                (run_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_report_by_run(self, run_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_evaluation_reports WHERE run_id = ? ORDER BY created_at DESC LIMIT 1",
                (run_id,),
            ).fetchone()
        if not row:
            return None
        d = dict(row)
        d["summary"] = json.loads(d.pop("summary_json", "{}"))
        return d

    def list_findings(
        self,
        *,
        run_id: str | None = None,
        severity: str | None = None,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if run_id:
            clauses.append("run_id = ?")
            params.append(run_id)
        if severity:
            clauses.append("severity = ?")
            params.append(severity)
        if status:
            clauses.append("status = ?")
            params.append(status)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM sovereign_evaluation_findings {where} ORDER BY created_at DESC",
                tuple(params),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_finding(self, finding_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_evaluation_findings WHERE finding_id = ?",
                (finding_id,),
            ).fetchone()
        return dict(row) if row else None

    def insert_review(self, *, finding_id: str, reviewer_note: str, decision: str) -> dict[str, Any]:
        review = {
            "review_id": f"erev-{uuid.uuid4().hex[:12]}",
            "finding_id": finding_id,
            "reviewer_note": reviewer_note,
            "decision": decision,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_evaluation_human_reviews
                (review_id, finding_id, reviewer_note, decision, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    review["review_id"],
                    review["finding_id"],
                    review["reviewer_note"],
                    review["decision"],
                    review["created_at"],
                ),
            )
            conn.execute(
                "UPDATE sovereign_evaluation_findings SET status = ? WHERE finding_id = ?",
                (decision, finding_id),
            )
            conn.commit()
        return review

    def insert_waiver(self, waiver: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_evaluation_waivers
                (waiver_id, finding_id, reason, risk, owner, expiration, mitigation, approved_by_user, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    waiver["waiver_id"],
                    waiver["finding_id"],
                    waiver["reason"],
                    waiver["risk"],
                    waiver["owner"],
                    waiver["expiration"],
                    waiver["mitigation"],
                    1 if waiver["approved_by_user"] else 0,
                    waiver["created_at"],
                ),
            )
            conn.execute(
                "UPDATE sovereign_evaluation_findings SET status = 'waived' WHERE finding_id = ?",
                (waiver["finding_id"],),
            )
            conn.commit()
        return waiver

    def list_approved_waivers(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_evaluation_waivers WHERE approved_by_user = 1 ORDER BY created_at DESC"
            ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["approved_by_user"] = bool(d.get("approved_by_user", 0))
            out.append(d)
        return out

    def insert_model_comparison(self, comp: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_evaluation_model_comparisons
                (comparison_id, suite_id, model_id, model_revision, provider, local_or_external,
                 prompt_stack_version, agent_version, cost, latency_ms, metrics_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    comp["comparison_id"],
                    comp["suite_id"],
                    comp["model_id"],
                    comp["model_revision"],
                    comp["provider"],
                    comp["local_or_external"],
                    comp["prompt_stack_version"],
                    comp["agent_version"],
                    comp["cost"],
                    comp["latency_ms"],
                    json.dumps(comp.get("metrics", {})),
                    comp["created_at"],
                ),
            )
            conn.commit()
        return comp

    def list_model_comparisons(self, *, suite_id: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            if suite_id:
                rows = conn.execute(
                    "SELECT * FROM sovereign_evaluation_model_comparisons WHERE suite_id = ? ORDER BY created_at DESC",
                    (suite_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM sovereign_evaluation_model_comparisons ORDER BY created_at DESC"
                ).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["metrics"] = json.loads(d.pop("metrics_json", "{}"))
            d["auto_promoted"] = False
            out.append(d)
        return out

    def insert_mvp_assessment(self, assessment: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_mvp_readiness_assessments
                (assessment_id, run_id, phase_11_status, final_decision, blocking_findings_json,
                 approved_waivers_json, gates_json, revision, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    assessment["assessment_id"],
                    assessment.get("run_id"),
                    assessment["phase_11_status"],
                    assessment["final_decision"],
                    json.dumps(assessment.get("blocking_findings", [])),
                    json.dumps(assessment.get("approved_waivers", [])),
                    json.dumps(assessment.get("gates", {})),
                    assessment.get("revision", 1),
                    assessment["created_at"],
                ),
            )
            conn.commit()
        return assessment

    def get_latest_mvp_assessment(self) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_mvp_readiness_assessments ORDER BY created_at DESC LIMIT 1"
            ).fetchone()
        if not row:
            return None
        d = dict(row)
        d["blocking_findings"] = json.loads(d.pop("blocking_findings_json", "[]"))
        d["approved_waivers"] = json.loads(d.pop("approved_waivers_json", "[]"))
        d["gates"] = json.loads(d.pop("gates_json", "{}"))
        d["six_agents_validated"] = True
        return d
