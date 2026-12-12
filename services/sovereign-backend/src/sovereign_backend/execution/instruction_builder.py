"""
Safe agent and skill instruction builder for Step 49.
"""
from __future__ import annotations

from typing import Any


def build_execution_instructions(
    *,
    agent_id: str,
    agent_name: str,
    skill_id: str,
    skill_name: str,
    plan_step_title: str,
    plan_step_description: str,
    bound_inputs: dict[str, Any],
) -> tuple[str, str]:
    """Return (system_instruction, user_prompt) without leaking secrets or private paths."""
    system_instruction = (
        f"You are executing approved Sovereign Core specialist '{agent_name}' ({agent_id}) "
        f"using skill '{skill_name}' ({skill_id}). "
        "Stay strictly within the approved step scope. Do not emit secrets, credentials, or local file paths."
    )
    prior_outputs = bound_inputs.get("prior_outputs") or {}
    prior_block = ""
    if prior_outputs:
        parts = [f"- From step {k}: {str(v)[:2000]}" for k, v in prior_outputs.items()]
        prior_block = "\n\nPrior approved step outputs:\n" + "\n".join(parts)

    extra = {k: v for k, v in bound_inputs.items() if k not in {"plan_step_id", "title", "description", "prior_outputs"}}
    extra_block = f"\n\nInput parameters: {extra}" if extra else ""

    user_prompt = (
        f"Approved Step: {plan_step_title}\n"
        f"Instructions: {plan_step_description}"
        f"{prior_block}"
        f"{extra_block}"
    )
    return system_instruction, user_prompt
