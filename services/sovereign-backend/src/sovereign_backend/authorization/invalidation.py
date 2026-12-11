"""
Grant & Approval invalidation checks (Step 48).
Invalidates grants on expiration, Emergency Stop, disabled agent, or policy change.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sovereign_backend.authorization.models import AuthorizationGrantRecord
from sovereign_backend.provider_security import ProviderSecurityService


def check_grant_validity(
    grant: AuthorizationGrantRecord,
    *,
    current_policy_version_id: str,
    agent_enabled: bool,
    provider_security: ProviderSecurityService | None,
) -> tuple[bool, str | None]:
    if grant.status != "active":
        return False, f"grant_status_{grant.status}"
    if grant.expires_at <= datetime.now(timezone.utc).isoformat():
        return False, "grant_expired"
    if grant.policy_version_id != current_policy_version_id:
        return False, "policy_version_changed"
    if not agent_enabled:
        return False, "agent_disabled"
    if "external-provider.generate" in grant.permissions and provider_security is not None:
        gw = provider_security.state_controller.get_state()
        if gw.emergency_stopped or not gw.external_providers_enabled:
            return False, "external_gateway_stopped_or_disabled"
    return True, None
