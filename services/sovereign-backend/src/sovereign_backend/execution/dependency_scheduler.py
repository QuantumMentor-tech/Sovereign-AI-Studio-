"""
Deterministic sequential dependency scheduler for approved plan steps.
"""
from __future__ import annotations

from collections import deque
from typing import Any


class DependencyScheduleError(ValueError):
    """Raised when plan step dependencies contain cycles or unknown step references."""


def schedule_plan_steps(steps: list[Any]) -> list[Any]:
    """Return approved plan steps in valid deterministic topological execution order."""
    if not steps:
        raise DependencyScheduleError("Plan contains no steps to execute.")

    by_id: dict[str, Any] = {s.plan_step_id: s for s in steps}
    in_degree: dict[str, int] = {s.plan_step_id: 0 for s in steps}
    dependents: dict[str, list[str]] = {s.plan_step_id: [] for s in steps}

    for step in steps:
        deps = getattr(step, "depends_on", []) or []
        for dep_id in deps:
            if dep_id not in by_id:
                raise DependencyScheduleError(
                    f"Plan step '{step.plan_step_id}' depends on unknown step '{dep_id}'."
                )
            if dep_id == step.plan_step_id:
                raise DependencyScheduleError(
                    f"Plan step '{step.plan_step_id}' cannot depend on itself."
                )
            in_degree[step.plan_step_id] += 1
            dependents[dep_id].append(step.plan_step_id)

    ordered_initial = sorted(
        [s for s in steps if in_degree[s.plan_step_id] == 0],
        key=lambda s: (getattr(s, "sequence_hint", 0), s.plan_step_id),
    )
    queue: deque[Any] = deque(ordered_initial)
    result: list[Any] = []

    while queue:
        current = queue.popleft()
        result.append(current)
        next_ready: list[Any] = []
        for dep_target_id in dependents[current.plan_step_id]:
            in_degree[dep_target_id] -= 1
            if in_degree[dep_target_id] == 0:
                next_ready.append(by_id[dep_target_id])
        next_ready.sort(key=lambda s: (getattr(s, "sequence_hint", 0), s.plan_step_id))
        queue.extend(next_ready)

    if len(result) != len(steps):
        raise DependencyScheduleError("Plan step dependency graph contains a cycle.")

    return result
