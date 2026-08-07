"""
Database health integration — Step 25.
Builds ComponentHealth for the database from DatabaseManager state.
No path, no db ID, no raw SQL in health response.
"""
from __future__ import annotations
from typing import TYPE_CHECKING

from sovereign_backend.health.models import ComponentHealth, HealthStatus

if TYPE_CHECKING:
    from sovereign_backend.database.manager import DatabaseManager

__all__ = ["get_database_component_health"]

_STATUS_TO_HEALTH: dict[str, HealthStatus] = {
    "not-configured":   "not-configured",
    "initializing":     "unavailable",
    "ready":            "healthy",
    "migration-required": "unhealthy",
    "schema-too-new":   "unhealthy",
    "checksum-mismatch": "unhealthy",
    "integrity-failed": "unhealthy",
    "unavailable":      "unavailable",
}

_STATUS_MESSAGES: dict[str, str] = {
    "migration-required": "Schema migration required",
    "schema-too-new":     "Schema version newer than application",
    "checksum-mismatch":  "Migration checksum mismatch",
    "integrity-failed":   "Integrity check failed",
    "unavailable":        "Database unavailable",
    "initializing":       "Initializing",
}


def get_database_component_health(manager: "DatabaseManager | None") -> ComponentHealth:
    """Return a ComponentHealth for the database. Safe — no paths, no IDs."""
    if manager is None:
        return ComponentHealth(name="database", status="not-configured")

    db_status = manager.status
    health_status = _STATUS_TO_HEALTH.get(db_status, "unavailable")
    message = _STATUS_MESSAGES.get(db_status)

    return ComponentHealth(name="database", status=health_status, message=message)
