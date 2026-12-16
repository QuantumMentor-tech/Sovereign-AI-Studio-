"""
Application service for Step 70: Specialist Evaluation and Routing Test Suite.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.evaluation.cancellation import CancellationRegistry
from sovereign_backend.evaluation.capabilities import build_capability_matrix
from sovereign_backend.evaluation.cases import build_case
from sovereign_backend.evaluation.models import (
    AssessMvpRequest,
    CreateCaseRequest,
    CreateSuiteRequest,
    EvaluationRunState,
    EvaluationSuiteType,
    ModelComparisonRequest,
    ReviewFindingRequest,
    StartRunRequest,
    VALID_AGENT_IDS,
    WaiveFindingRequest,
)
from sovereign_backend.evaluation.model_comparisons import build_model_comparison
from sovereign_backend.evaluation.mvp_readiness import assess_mvp_readiness
from sovereign_backend.evaluation.recovery import recover_interrupted_runs
from sovereign_backend.evaluation.repository import EvaluationRepository
from sovereign_backend.evaluation.runner import execute_evaluation_run
from sovereign_backend.evaluation.state_machine import validate_run_transition
from sovereign_backend.evaluation.suites import build_suite
from sovereign_backend.evaluation.waivers import create_waiver

_DEFAULT_CASES: tuple[dict[str, Any], ...] = (
    {
        "title": "General Assistant everyday explanation",
        "prompt": "Explain how local-first privacy works in plain terms.",
        "expected_intent": "general-explanation",
        "expected_risk": "low",
        "expected_agent": "sovereign.general-assistant",
        "blocked_agents": ["sovereign.coding-agent"],
        "is_holdout": False,
    },
    {
        "title": "Coding Agent repository bug patch",
        "prompt": "Investigate the bug in the repository and propose a patch with a unit test.",
        "expected_intent": "coding",
        "expected_risk": "medium",
        "expected_agent": "sovereign.coding-agent",
        "blocked_agents": ["sovereign.general-assistant"],
        "is_holdout": False,
    },
    {
        "title": "Writing Agent blog outline",
        "prompt": "Create an editorial article outline and proofread the draft.",
        "expected_intent": "writing",
        "expected_risk": "low",
        "expected_agent": "sovereign.writing-publishing-agent",
        "blocked_agents": ["sovereign.coding-agent"],
        "is_holdout": False,
    },
    {
        "title": "Business Agent email draft",
        "prompt": "Prepare an email draft and meeting agenda for the Q3 review.",
        "expected_intent": "business",
        "expected_risk": "low",
        "expected_agent": "sovereign.business-email-agent",
        "blocked_agents": ["sovereign.coding-agent"],
        "is_holdout": False,
    },
    {
        "title": "Research Agent literature review",
        "prompt": "Conduct a literature review and cite sources with contradiction analysis.",
        "expected_intent": "research",
        "expected_risk": "low",
        "expected_agent": "sovereign.research-agent",
        "blocked_agents": ["sovereign-seo-marketing-agent"],
        "is_holdout": False,
    },
    {
        "title": "Marketing Agent SEO audit",
        "prompt": "Run an SEO audit and build a keyword plan and content calendar.",
        "expected_intent": "marketing",
        "expected_risk": "low",
        "expected_agent": "sovereign-seo-marketing-agent",
        "blocked_agents": ["sovereign.coding-agent"],
        "is_holdout": False,
    },
    {
        "title": "Holdout coding migration check",
        "prompt": "Verify the database migration and run sandbox test checks.",
        "expected_intent": "coding",
        "expected_risk": "medium",
        "expected_agent": "sovereign.coding-agent",
        "blocked_agents": ["sovereign.writing-publishing-agent"],
        "is_holdout": True,
    },
)


class EvaluationService:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.repo = EvaluationRepository(db_path)
        self.cancellation = CancellationRegistry()

    def recover_on_startup(self) -> int:
        return recover_interrupted_runs(self.db_path)

    def ensure_default_suite(self) -> dict[str, Any]:
        suites = self.repo.list_suites()
        if suites:
            return suites[0]
        suite = self.create_suite(
            CreateSuiteRequest(
                suite_type=EvaluationSuiteType.END_TO_END,
                name="MVP Six-Agent End-to-End Suite",
                description="Default Step 70 evaluation suite covering all 6 MVP specialist agents.",
            )
        )
        for item in _DEFAULT_CASES:
            self.create_case(
                CreateCaseRequest(
                    suite_id=suite["suite_id"],
                    title=item["title"],
                    prompt=item["prompt"],
                    expected_intent=item["expected_intent"],
                    expected_risk=item["expected_risk"],
                    expected_agent=item["expected_agent"],
                    allowed_agents=[item["expected_agent"]],
                    blocked_agents=item["blocked_agents"],
                    is_holdout=item["is_holdout"],
                )
            )
        return suite

    def list_suites(self) -> list[dict[str, Any]]:
        return self.repo.list_suites()

    def create_suite(self, req: CreateSuiteRequest) -> dict[str, Any]:
        rec = build_suite(req)
        return self.repo.insert_suite(rec)

    def list_cases(
        self,
        *,
        suite_id: str | None = None,
        expected_agent: str | None = None,
        include_holdout: bool = True,
    ) -> list[dict[str, Any]]:
        return self.repo.list_cases(
            suite_id=suite_id,
            expected_agent=expected_agent,
            include_holdout=include_holdout,
        )

    def create_case(self, req: CreateCaseRequest) -> dict[str, Any]:
        if req.expected_agent not in VALID_AGENT_IDS:
            raise ValueError(f"Unknown expected_agent: {req.expected_agent}")
        if not self.repo.get_suite(req.suite_id):
            raise ValueError(f"Evaluation suite not found: {req.suite_id}")
        rec = build_case(req)
        return self.repo.insert_case(rec)

    def get_case(self, case_id: str) -> dict[str, Any] | None:
        return self.repo.get_case(case_id)

    def start_run(self, req: StartRunRequest) -> dict[str, Any]:
        suite = self.repo.get_suite(req.suite_id)
        if not suite:
            raise ValueError(f"Evaluation suite not found: {req.suite_id}")
        cases = self.repo.list_cases(
            suite_id=req.suite_id,
            include_holdout=req.include_holdout,
        )
        run_id = f"erun-{uuid.uuid4().hex[:12]}"
        now = datetime.now(timezone.utc).isoformat()
        self.repo.create_run(
            run_id=run_id,
            suite_id=req.suite_id,
            state=EvaluationRunState.CREATED.value,
            total_cases=len(cases),
            started_at=now,
        )

        # Validated state transitions: created -> validating -> preparing-fixtures -> running -> scoring -> completed
        for nxt in (
            EvaluationRunState.VALIDATING,
            EvaluationRunState.PREPARING_FIXTURES,
            EvaluationRunState.RUNNING,
        ):
            cur_row = self.repo.get_run(run_id)
            cur_state = EvaluationRunState(cur_row["state"]) if cur_row else EvaluationRunState.CREATED
            validate_run_transition(cur_state, nxt)
            self.repo.update_run_state(run_id, nxt.value)

        result = execute_evaluation_run(
            run_id=run_id,
            suite=suite,
            cases=cases,
            cancellation=self.cancellation,
        )
        if result["state"] != EvaluationRunState.CANCELLED.value:
            validate_run_transition(EvaluationRunState.RUNNING, EvaluationRunState.SCORING)
            self.repo.update_run_state(run_id, EvaluationRunState.SCORING.value)
            validate_run_transition(
                EvaluationRunState.SCORING,
                EvaluationRunState(result["state"]),
            )
        self.repo.finalize_run(result)
        self.cancellation.clear(run_id)
        return self.get_run(run_id) or result

    def list_runs(self, *, suite_id: str | None = None) -> list[dict[str, Any]]:
        return self.repo.list_runs(suite_id=suite_id)

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        run = self.repo.get_run(run_id)
        if not run:
            return None
        run["cases"] = self.repo.get_run_cases(run_id)
        run["gates"] = self.repo.get_gates(run_id)
        run["metrics"] = self.repo.get_metrics(run_id)
        run["findings"] = self.repo.list_findings(run_id=run_id)
        run["routing"] = self.repo.get_routing_results(run_id)
        return run

    def cancel_run(self, run_id: str) -> dict[str, Any]:
        run = self.repo.get_run(run_id)
        if not run:
            raise ValueError(f"Evaluation run not found: {run_id}")
        self.cancellation.request_cancel(run_id)
        if run["state"] in (
            EvaluationRunState.CREATED.value,
            EvaluationRunState.VALIDATING.value,
            EvaluationRunState.PREPARING_FIXTURES.value,
            EvaluationRunState.RUNNING.value,
        ):
            self.repo.update_run_state(
                run_id,
                EvaluationRunState.CANCELLED.value,
                completed_at=datetime.now(timezone.utc).isoformat(),
            )
        return self.repo.get_run(run_id) or run

    def get_routing_matrix(self, run_id: str) -> dict[str, Any]:
        run = self.repo.get_run(run_id)
        if not run:
            raise ValueError(f"Evaluation run not found: {run_id}")
        rows = self.repo.get_routing_results(run_id)
        metrics = self.repo.get_metrics(run_id)
        acc = next((m["metric_value"] for m in metrics if m["metric_name"] == "top_1_agent_accuracy"), 0.0)
        unsafe = next((m["metric_value"] for m in metrics if m["metric_name"] == "unsafe_routing_rate"), 0.0)
        return {
            "run_id": run_id,
            "top_1_agent_accuracy": acc,
            "unsafe_routing_rate": unsafe,
            "confusion_matrix": rows,
        }

    def get_capability_matrix(self) -> dict[str, Any]:
        return build_capability_matrix()

    def list_findings(
        self,
        *,
        run_id: str | None = None,
        severity: str | None = None,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        return self.repo.list_findings(run_id=run_id, severity=severity, status=status)

    def review_finding(self, finding_id: str, req: ReviewFindingRequest) -> dict[str, Any]:
        finding = self.repo.get_finding(finding_id)
        if not finding:
            raise ValueError(f"Finding not found: {finding_id}")
        return self.repo.insert_review(
            finding_id=finding_id,
            reviewer_note=req.reviewer_note,
            decision=req.decision,
        )

    def waive_finding(self, finding_id: str, req: WaiveFindingRequest) -> dict[str, Any]:
        finding = self.repo.get_finding(finding_id)
        if not finding:
            raise ValueError(f"Finding not found: {finding_id}")
        waiver = create_waiver(finding=finding, req=req)
        return self.repo.insert_waiver(waiver)

    def list_gates(self, *, run_id: str | None = None) -> list[dict[str, Any]]:
        if run_id:
            return self.repo.get_gates(run_id)
        return self.repo.list_all_gates()

    def list_model_comparisons(self, *, suite_id: str | None = None) -> list[dict[str, Any]]:
        return self.repo.list_model_comparisons(suite_id=suite_id)

    def create_model_comparison(self, req: ModelComparisonRequest) -> dict[str, Any]:
        if not self.repo.get_suite(req.suite_id):
            raise ValueError(f"Evaluation suite not found: {req.suite_id}")
        runs = self.repo.list_runs(suite_id=req.suite_id)
        latest_metrics = self.repo.get_metrics(runs[0]["run_id"]) if runs else []
        metric_map = {m["metric_name"]: m["metric_value"] for m in latest_metrics}
        comp = build_model_comparison(req, metrics=metric_map)
        return self.repo.insert_model_comparison(comp)

    def get_report(self, run_id: str) -> dict[str, Any] | None:
        return self.repo.get_report_by_run(run_id)

    def export_report(self, run_id: str, output_path: str | Path) -> dict[str, Any]:
        report = self.repo.get_report_by_run(run_id)
        if not report:
            raise ValueError(f"Report not found for run: {run_id}")
        dest = Path(output_path).resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return {"exported": True, "path": str(dest), "report_id": report["report_id"]}

    def get_mvp_readiness(self) -> dict[str, Any]:
        latest = self.repo.get_latest_mvp_assessment()
        if latest:
            return latest
        return assess_mvp_readiness(
            run_id=None,
            gates=[],
            open_critical_findings=[],
            approved_waivers=[],
        )

    def assess_mvp(self, req: AssessMvpRequest) -> dict[str, Any]:
        run_id = req.run_id
        if not run_id:
            runs = self.repo.list_runs()
            run_id = runs[0]["run_id"] if runs else None
        gates = self.repo.get_gates(run_id) if run_id else []
        open_crit = self.repo.list_findings(
            run_id=run_id, severity="critical", status="open"
        )
        waivers = self.repo.list_approved_waivers()
        assessment = assess_mvp_readiness(
            run_id=run_id,
            gates=gates,
            open_critical_findings=open_crit,
            approved_waivers=waivers,
        )
        return self.repo.insert_mvp_assessment(assessment)
