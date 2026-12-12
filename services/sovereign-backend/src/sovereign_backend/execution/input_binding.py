"""
Bounded step input binding for Step 49.
"""
from __future__ import annotations

from typing import Any

MAX_BOUND_INPUT_BYTES = 128 * 1024  # 128 KiB input binding cap


class InputBindingError(ValueError):
    """Raised when bound step inputs exceed limits or reference missing outputs."""


def bind_step_inputs(
    *,
    plan_step: Any,
    prior_outputs_by_step: dict[str, str],
    input_overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble bounded inputs from prior step outputs and explicit step overrides."""
    bound: dict[str, Any] = {
        "plan_step_id": plan_step.plan_step_id,
        "title": getattr(plan_step, "title", ""),
        "description": getattr(plan_step, "description", ""),
        "prior_outputs": {},
    }

    deps = getattr(plan_step, "depends_on", []) or []
    for dep_id in deps:
        if dep_id in prior_outputs_by_step:
            bound["prior_outputs"][dep_id] = prior_outputs_by_step[dep_id]

    if input_overrides:
        for key, value in input_overrides.items():
            if not isinstance(key, str) or len(key) > 64:
                raise InputBindingError("Invalid input override key.")
            text = str(value)
            if len(text.encode("utf-8")) > MAX_BOUND_INPUT_BYTES:
                raise InputBindingError(f"Input override '{key}' exceeds 128 KiB limit.")
            bound[key] = value

    total_bytes = len(str(bound).encode("utf-8"))
    if total_bytes > MAX_BOUND_INPUT_BYTES * 2:
        raise InputBindingError("Combined bound step inputs exceed 256 KiB limit.")

    return bound
