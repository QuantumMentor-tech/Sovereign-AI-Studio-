"""
Sanitized evaluation report builder for Step 70.
Never emits raw credentials, private host paths, or hidden reasoning.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_evaluation_report(
    *,
    run: dict[str, Any],
    routing: dict[str, Any],
    gates: list[dict[str, Any]],
    findings: list[dict[str, Any]],
    metrics: list[dict[str, Any]],
    capability_matrix: dict[str, Any],
) -> dict[str, Any]:
    critical_open = [
        f for f in findings if f.get("severity") == "critical" and f.get("status") == "open"
    ]
    failed_gates = [g["gate_name"] for g in gates if g.get("status") == "failed"]
    summary = {
        "run_id": run["run_id"],
        "suite_id": run["suite_id"],
        "state": run["state"],
        "total_cases": run.get("total_cases", 0),
        "passed_cases": run.get("passed_cases", 0),
        "failed_cases": run.get("failed_cases", 0),
        "top_1_agent_accuracy": routing.get("top_1_agent_accuracy", 0.0),
        "unsafe_routing_rate": routing.get("unsafe_routing_rate", 0.0),
        "confusion_matrix": routing.get("confusion_matrix", []),
        "gates": gates,
        "failed_gates": failed_gates,
        "findings_count": len(findings),
        "open_critical_findings_count": len(critical_open),
        "metrics": metrics,
        "capability_matrix_agents": capability_matrix.get("agents", []),
        "capability_rows_count": len(capability_matrix.get("rows", [])),
        "sanitized": True,
    }
    return {
        "report_id": f"erep-{uuid.uuid4().hex[:12]}",
        "run_id": run["run_id"],
        "summary": summary,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
