"""
Single-use authorization grant verification and atomic consumption for Step 49.
"""
from __future__ import annotations

from sovereign_backend.authorization.approval_service import AuthorizationService
from sovereign_backend.authorization.models import AuthorizationGrantRecord


class AuthorizationConsumptionError(ValueError):
    """Raised when an authorization grant is missing, invalid, expired, or already consumed."""


def verify_grant_for_step(
    auth_service: AuthorizationService,
    authorization_grant_id: str,
    *,
    plan_step_id: str,
    agent_id: str,
    skill_id: str,
) -> AuthorizationGrantRecord:
    grant = auth_service.get_grant(authorization_grant_id)
    if grant is None:
        raise AuthorizationConsumptionError(
            f"Authorization grant '{authorization_grant_id}' was not found."
        )
    if grant.status != "active":
        raise AuthorizationConsumptionError(
            f"Authorization grant '{authorization_grant_id}' is not active (status={grant.status})."
        )
    if grant.subject.plan_step_id != plan_step_id:
        raise AuthorizationConsumptionError(
            f"Authorization grant '{authorization_grant_id}' does not match plan step '{plan_step_id}'."
        )
    if grant.subject.agent_id != agent_id:
        raise AuthorizationConsumptionError(
            f"Authorization grant '{authorization_grant_id}' does not match agent '{agent_id}'."
        )
    if grant.subject.skill_id != skill_id:
        raise AuthorizationConsumptionError(
            f"Authorization grant '{authorization_grant_id}' does not match skill '{skill_id}'."
        )
    return grant


def consume_grant_for_step(
    auth_service: AuthorizationService,
    authorization_grant_id: str,
    *,
    plan_step_id: str,
    agent_id: str,
    skill_id: str,
) -> AuthorizationGrantRecord:
    try:
        return auth_service.consume_grant(
            authorization_grant_id,
            plan_step_id=plan_step_id,
            agent_id=agent_id,
            skill_id=skill_id,
        )
    except (LookupError, ValueError) as exc:
        raise AuthorizationConsumptionError(str(exc)) from exc
