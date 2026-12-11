"""
Directed Acyclic Graph (DAG) validator, cycle detector, and topological sorter (Step 45).
Enforces: no self-dependencies, no duplicate edges, no removed step references,
no cycles, and maximum dependency depth <= 20.
"""
from __future__ import annotations

from collections import defaultdict, deque

from sovereign_backend.planning.models import (
    MAX_DEPENDENCY_DEPTH,
    MAX_DEPENDENCY_EDGES,
    PlanDependencyRecord,
    PlanStepRecord,
)


def validate_dependency_graph(
    steps: list[PlanStepRecord],
    dependencies: list[PlanDependencyRecord],
) -> tuple[bool, list[str], list[str]]:
    """
    Returns (is_valid, error_messages, topological_order_step_ids).
    """
    errors: list[str] = []
    active_ids = {s.plan_step_id for s in steps if s.state != "removed"}

    if len(dependencies) > MAX_DEPENDENCY_EDGES:
        errors.append(
            f"Dependency edge count ({len(dependencies)}) exceeds maximum ({MAX_DEPENDENCY_EDGES})."
        )

    seen_edges: set[tuple[str, str]] = set()
    adj: dict[str, list[str]] = defaultdict(list)
    in_degree: dict[str, int] = {sid: 0 for sid in active_ids}

    for dep in dependencies:
        pred = dep.predecessor_step_id
        succ = dep.successor_step_id
        if pred == succ:
            errors.append(f"Self-dependency detected on step '{pred}'.")
            continue
        if pred not in active_ids or succ not in active_ids:
            errors.append(
                f"Dependency references missing or removed step ('{pred}' -> '{succ}')."
            )
            continue
        edge = (pred, succ)
        if edge in seen_edges:
            errors.append(f"Duplicate dependency edge ('{pred}' -> '{succ}').")
            continue
        seen_edges.add(edge)
        adj[pred].append(succ)
        in_degree[succ] += 1

    # Kahn's algorithm for cycle detection & topological order + longest-path depth
    queue: deque[str] = deque(sorted(sid for sid, deg in in_degree.items() if deg == 0))
    order: list[str] = []
    depth: dict[str, int] = {sid: 1 for sid in active_ids}

    while queue:
        curr = queue.popleft()
        order.append(curr)
        for nxt in adj[curr]:
            depth[nxt] = max(depth[nxt], depth[curr] + 1)
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                queue.append(nxt)

    if len(order) != len(active_ids):
        errors.append("Cycle detected in plan dependency graph.")
        return False, errors, []

    max_depth = max(depth.values(), default=0)
    if max_depth > MAX_DEPENDENCY_DEPTH:
        errors.append(
            f"Dependency depth ({max_depth}) exceeds maximum ({MAX_DEPENDENCY_DEPTH})."
        )
        return False, errors, order

    return len(errors) == 0, errors, order
