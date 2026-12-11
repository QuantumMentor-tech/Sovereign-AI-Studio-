"""
Optional schema-constrained local-model planner (Step 45).
External providers are NEVER used for planning.
"""
from __future__ import annotations

from typing import Callable

from sovereign_backend.planning.models import MAX_PLAN_STEPS

ALLOWED_STEP_KINDS = frozenset(
    {
        "analysis",
        "information-gathering",
        "content-generation",
        "content-editing",
        "code-generation",
        "code-review",
        "data-transformation",
        "decision",
        "human-review",
        "configuration",
        "validation",
        "future-tool-operation",
        "future-agent-operation",
    }
)


def propose_local_plan(
    *,
    request_text: str,
    has_secret_findings: bool,
    local_planner_fn: Callable[[str], dict[str, object] | None] | None = None,
) -> dict[str, object] | None:
    if local_planner_fn is None or has_secret_findings:
        return None
    raw = local_planner_fn(request_text)
    if not isinstance(raw, dict):
        return None
    steps = raw.get("steps")
    if not isinstance(steps, list) or len(steps) == 0 or len(steps) > MAX_PLAN_STEPS:
        return None
    for s in steps:
        if not isinstance(s, dict):
            return None
        if str(s.get("step_kind", "")) not in ALLOWED_STEP_KINDS:
            return None
    return raw
