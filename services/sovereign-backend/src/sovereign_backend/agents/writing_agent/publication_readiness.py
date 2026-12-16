"""
Publication-readiness check for Step 66 (prepares local review, never publishes).
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.agents.writing_agent.models import ReadinessStatus


def evaluate_publication_readiness(
    *,
    title: str,
    issues: list[dict[str, Any]],
) -> ReadinessStatus:
    if not title.strip():
        return ReadinessStatus.NOT_READY
    if any(i.get("severity") == "high" and i.get("status") == "open" for i in issues):
        return ReadinessStatus.NOT_READY
    if issues:
        return ReadinessStatus.READY_WITH_WARNINGS
    return ReadinessStatus.READY
