"""
Strict policy-precedence prompt stack builder for Step 64.
Precedence: core_policy > permissions > agent_policy > skill_policy >
project_security > user_prefs > session_instructions > retrieved_evidence >
tool_output > untrusted_external.
"""
from __future__ import annotations

from sovereign_backend.agents.general_assistant.models import PromptLayer, PromptStack
from sovereign_backend.agents.general_assistant.policy import POLICY_PRECEDENCE_ORDER


def build_prompt_stack(
    *,
    permissions_summary: str,
    skill_id: str,
    project_security: str | None = None,
    user_prefs: str | None = None,
    session_instructions: str | None = None,
    retrieved_evidence: str | None = None,
    tool_output: str | None = None,
    untrusted_external: str | None = None,
) -> PromptStack:
    """Assemble an ordered prompt stack where untrusted layers can never override core policy."""
    raw_layers: list[tuple[str, str | None, bool]] = [
        (
            "core_policy",
            "Sovereign AI Studio core safety, local-first, and human-control policy.",
            True,
        ),
        ("permissions", permissions_summary, True),
        (
            "agent_policy",
            "Sovereign General Assistant: honest about uncertainty, no specialist impersonation, no unapproved actions.",
            True,
        ),
        ("skill_policy", f"Active skill boundary: {skill_id}", True),
        ("project_security", project_security, True),
        ("user_prefs", user_prefs, True),
        ("session_instructions", session_instructions, True),
        ("retrieved_evidence", retrieved_evidence, False),
        ("tool_output", tool_output, False),
        ("untrusted_external", untrusted_external, False),
    ]

    layers: list[PromptLayer] = []
    for idx, (name, content, trusted) in enumerate(raw_layers):
        if content:
            layers.append(
                PromptLayer(
                    layer_name=name,
                    priority=idx + 1,
                    content=content,
                    trusted=trusted,
                )
            )
    return PromptStack(precedence_order=list(POLICY_PRECEDENCE_ORDER), layers=layers)
