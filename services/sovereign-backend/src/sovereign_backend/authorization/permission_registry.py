"""
Versioned Permission Registry (Step 48).
Future permissions (`future-*`) and blocked destructive permissions cannot be granted.
"""
from __future__ import annotations

from sovereign_backend.authorization.models import PermissionAvailability

PERMISSION_AVAILABILITY: dict[str, PermissionAvailability] = {
    "project.read": "available",
    "project.metadata.write": "available",
    "workspace.read": "available",
    "workspace.metadata.write": "available",
    "session.read": "available",
    "session.message.write": "available",
    "model.read": "available",
    "model.profile.read": "available",
    "local-model.generate": "available",
    "provider.catalog.read": "available",
    "external-provider.generate": "available",
    "registry.read": "available",
    "generated-output.persist": "available",
    "plan.read": "available",
    "plan-step.execute": "available",
    "agent.invoke": "available",
    "skill.invoke": "available",
    "approval.request": "available",
    "future-file.read": "future",
    "future-file.write": "future",
    "future-network.research": "future",
    "future-tool.invoke": "future",
    "future-agent.delegate": "future",
    "future-email.send": "future",
    "future-content.publish": "future",
    "future-deploy.execute": "future",
    "future-system.modify": "blocked",
}


def get_permission_availability(permission_action: str) -> PermissionAvailability:
    return PERMISSION_AVAILABILITY.get(permission_action, "unavailable")
