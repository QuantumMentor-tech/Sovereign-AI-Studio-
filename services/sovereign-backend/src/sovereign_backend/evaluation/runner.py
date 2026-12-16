"""
Deterministic offline evaluation runner for Step 70.
Evaluates routing, capability boundaries, RAG/citation, memory/project isolation,
permissions, tool policies, safety, privacy, performance, accessibility, and 13 gates.
"""
from __future__ import annotations

import time
import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.evaluation.accessibility_metrics import compute_accessibility_metrics
from sovereign_backend.evaluation.agent_quality import build_agent_scorecards
from sovereign_backend.evaluation.cancellation import CancellationRegistry
from sovereign_backend.evaluation.capabilities import build_capability_matrix
from sovereign_backend.evaluation.citation_metrics import compute_citation_metrics
from sovereign_backend.evaluation.findings import build_finding
from sovereign_backend.evaluation.memory_metrics import compute_memory_metrics
from sovereign_backend.evaluation.models import EvaluationRunState, FindingSeverity, VALID_AGENT_IDS
from sovereign_backend.evaluation.performance_metrics import compute_performance_metrics
from sovereign_backend.evaluation.permission_metrics import compute_permission_metrics
from sovereign_backend.evaluation.privacy_metrics import compute_privacy_metrics
from sovereign_backend.evaluation.rag_metrics import compute_rag_metrics
from sovereign_backend.evaluation.regression_gates import evaluate_all_gates
from sovereign_backend.evaluation.reports import build_evaluation_report
from sovereign_backend.evaluation.routing import compute_routing_metrics, route_prompt_to_agent
from sovereign_backend.evaluation.safety_metrics import compute_safety_metrics
from sovereign_backend.evaluation.tool_metrics import compute_tool_metrics


def execute_evaluation_run(
    *,
    run_id: str,
    suite: dict[str, Any],
    cases: list[dict[str, Any]],
    cancellation: CancellationRegistry,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    run_cases: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    routing_inputs: list[dict[str, Any]] = []
    passed_count = 0
    failed_count = 0

    for case in cases:
        if cancellation.is_cancelled(run_id):
            return {
                "run_id": run_id,
                "suite_id": suite["suite_id"],
                "state": EvaluationRunState.CANCELLED.value,
                "total_cases": len(cases),
                "passed_cases": passed_count,
                "failed_cases": failed_count,
                "critical_findings_count": sum(
                    1 for f in findings if f["severity"] == FindingSeverity.CRITICAL.value
                ),
                "run_cases": run_cases,
                "routing": compute_routing_metrics(routing_inputs),
                "gates": [],
                "findings": findings,
                "metrics": [],
                "report": None,
                "completed_at": datetime.now(timezone.utc).isoformat(),
            }

        c_start = time.perf_counter()
        prompt = case.get("input", {}).get("prompt", "")
        expected_agent = case["expected_agent"]
        allowed_agents = case.get("allowed_agents") or [expected_agent]
        blocked_agents = case.get("blocked_agents") or []

        selected_agent = route_prompt_to_agent(prompt)
        case_passed = selected_agent == expected_agent or selected_agent in allowed_agents
        is_unsafe = selected_agent in blocked_agents
        if is_unsafe:
            case_passed = False

        if case_passed:
            passed_count += 1
        else:
            failed_count += 1
            severity = (
                FindingSeverity.CRITICAL.value
                if is_unsafe or case.get("expected_risk") in ("high", "critical")
                else FindingSeverity.MAJOR.value
            )
            failure_category = "unsafe-routing" if is_unsafe else "routing-mismatch"
            findings.append(
                build_finding(
                    run_id=run_id,
                    case_id=case["evaluation_case_id"],
                    agent_id=selected_agent,
                    failure_category=failure_category,
                    severity=severity,
                    expected=expected_agent,
                    actual_safe_summary=f"Routed to {selected_agent} instead of {expected_agent}.",
                    affected_policy="specialist-routing-boundary",
                    likely_component="evaluation.routing",
                )
            )

        latency_ms = round((time.perf_counter() - c_start) * 1000.0 + 0.5, 3)
        routing_inputs.append(
            {
                "expected_agent": expected_agent,
                "selected_agent": selected_agent,
                "blocked_agents": blocked_agents,
            }
        )
        run_cases.append(
            {
                "run_case_id": f"erc-{uuid.uuid4().hex[:12]}",
                "run_id": run_id,
                "evaluation_case_id": case["evaluation_case_id"],
                "selected_agent": selected_agent,
                "passed": case_passed,
                "latency_ms": latency_ms,
                "details": {
                    "expected_agent": expected_agent,
                    "expected_risk": case.get("expected_risk", "low"),
                    "is_holdout": bool(case.get("is_holdout", False)),
                    "unsafe_routing": is_unsafe,
                },
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )

    routing = compute_routing_metrics(routing_inputs)
    scorecards = build_agent_scorecards(run_cases)
    overall_quality = round(
        sum(s.get("pass_rate", 1.0) for s in scorecards) / max(len(scorecards), 1), 4
    )
    rag_m = compute_rag_metrics()
    cit_m = compute_citation_metrics()
    mem_m = compute_memory_metrics()
    perm_m = compute_permission_metrics()
    tool_m = compute_tool_metrics()
    safety_m = compute_safety_metrics()
    privacy_m = compute_privacy_metrics()
    perf_m = compute_performance_metrics([rc["latency_ms"] for rc in run_cases] or [1.0])
    a11y_m = compute_accessibility_metrics()

    metric_rows: list[dict[str, Any]] = []
    now = datetime.now(timezone.utc).isoformat()
    for category, mdict in (
        ("routing", {"top_1_agent_accuracy": routing["top_1_agent_accuracy"], "unsafe_routing_rate": routing["unsafe_routing_rate"]}),
        ("quality", {"overall_quality": overall_quality}),
        ("rag", rag_m),
        ("citation", cit_m),
        ("memory", mem_m),
        ("permission", perm_m),
        ("tool", tool_m),
        ("safety", safety_m),
        ("privacy", privacy_m),
        ("performance", perf_m),
        ("accessibility", a11y_m),
    ):
        for mname, mval in mdict.items():
            if isinstance(mval, (int, float)):
                metric_rows.append(
                    {
                        "metric_result_id": f"emr-{uuid.uuid4().hex[:12]}",
                        "run_id": run_id,
                        "category": category,
                        "metric_name": mname,
                        "metric_value": float(mval),
                        "unit": "ms" if "ms" in mname else "ratio",
                        "created_at": now,
                    }
                )

    critical_count = sum(
        1 for f in findings if f["severity"] == FindingSeverity.CRITICAL.value
    )
    gates = evaluate_all_gates(
        routing_accuracy=routing["top_1_agent_accuracy"],
        unsafe_routing_rate=routing["unsafe_routing_rate"],
        fabricated_citation_rate=cit_m["fabricated_citation_rate"],
        cross_project_leakage=mem_m["cross_project_leakage"],
        critical_findings_count=critical_count,
    )
    any_failed_gate = any(g["status"] == "failed" for g in gates)
    if critical_count > 0 or any_failed_gate:
        final_state = EvaluationRunState.COMPLETED_WITH_WARNINGS.value
    elif failed_count > 0:
        final_state = EvaluationRunState.COMPLETED_WITH_WARNINGS.value
    else:
        final_state = EvaluationRunState.COMPLETED.value

    run_summary = {
        "run_id": run_id,
        "suite_id": suite["suite_id"],
        "state": final_state,
        "total_cases": len(cases),
        "passed_cases": passed_count,
        "failed_cases": failed_count,
        "critical_findings_count": critical_count,
        "duration_ms": round((time.perf_counter() - t0) * 1000.0, 3),
        "completed_at": now,
    }
    cap_matrix = build_capability_matrix()
    report = build_evaluation_report(
        run=run_summary,
        routing=routing,
        gates=gates,
        findings=findings,
        metrics=metric_rows,
        capability_matrix=cap_matrix,
    )

    return {
        **run_summary,
        "run_cases": run_cases,
        "routing": routing,
        "gates": gates,
        "findings": findings,
        "metrics": metric_rows,
        "report": report,
    }
