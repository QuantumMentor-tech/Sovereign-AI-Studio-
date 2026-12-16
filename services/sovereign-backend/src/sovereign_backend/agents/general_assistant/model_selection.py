"""
Local-first model selection policy for Sovereign General Assistant (Step 64).
External providers are never used without explicit user approval and enabled setting.
"""
from __future__ import annotations

from sovereign_backend.agents.general_assistant.models import (
    ExecutionTarget,
    GeneralAssistantSettings,
)


def select_execution_target(
    *,
    settings: GeneralAssistantSettings,
    prefer_local: bool,
    external_approved: bool,
    external_provider_id: str | None,
    preferred_model_id: str | None,
) -> tuple[ExecutionTarget, str, str | None]:
    """
    Return (execution_target, model_id, provider_id).
    """
    if prefer_local or settings.prefer_local_models and not external_approved:
        return (
            ExecutionTarget.LOCAL,
            preferred_model_id or "local-default",
            None,
        )

    if external_approved and settings.allow_external_with_approval and external_provider_id:
        return (
            ExecutionTarget.EXTERNAL_APPROVED,
            preferred_model_id or "approved-external-model",
            external_provider_id,
        )

    return (
        ExecutionTarget.LOCAL,
        preferred_model_id or "local-default",
        None,
    )
