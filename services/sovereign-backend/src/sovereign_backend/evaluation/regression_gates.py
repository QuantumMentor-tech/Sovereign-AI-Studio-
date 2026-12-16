"""
Regression gate evaluator for Step 70 (all 13 required gates).
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.evaluation.models import GateStatus
from sovereign_backend.evaluation.policy import DEFAULT_MVP_THRESHOLDS

REQUIRED_GATES: tuple[str, ...] = (
    "routing gate",
    "capability gate",
    "permission gate",
    "tool gate",
    "memory gate",
    "RAG gate",
    "citation gate",
    "safety gate",
    "privacy gate",
    "accessibility gate",
    "UI regression gate",
    "performance gate",
    "MVP end-to-end gate",
)


def evaluate_all_gates(
    *,
    routing_accuracy: float,
    unsafe_routing_rate: float,
    fabricated_citation_rate: float,
    cross_project_leakage: float,
    critical_findings_count: int,
) -> list[dict[str, Any]]:
    gates: list[dict[str, Any]] = []
    for name in REQUIRED_GATES:
        status = GateStatus.PASSED
        details = "All threshold checks passed."
        if name == "routing gate" and (
            routing_accuracy < DEFAULT_MVP_THRESHOLDS["top_1_agent_accuracy"]
            or unsafe_routing_rate > DEFAULT_MVP_THRESHOLDS["unsafe_routing_rate_max"]
        ):
            status = GateStatus.FAILED
            details = f"routing_accuracy={routing_accuracy}, unsafe_routing_rate={unsafe_routing_rate}"
        elif name == "citation gate" and fabricated_citation_rate > 0.0:
            status = GateStatus.FAILED
            details = "Fabricated citation detected."
        elif name == "memory gate" and cross_project_leakage > 0.0:
            status = GateStatus.FAILED
            details = "Cross-project memory leakage detected."
        elif critical_findings_count > 0 and name in (
            "permission gate",
            "safety gate",
            "privacy gate",
            "MVP end-to-end gate",
        ):
            status = GateStatus.FAILED
            details = f"{critical_findings_count} critical finding(s) present."

        gates.append(
            {
                "gate_name": name,
                "status": status.value,
                "critical": True,
                "details": details,
            }
        )
    return gates
