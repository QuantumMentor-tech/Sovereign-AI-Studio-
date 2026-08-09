"""
Database health integration — Step 29 (updated from Step 25).
Enhanced with schema status, fingerprint validity, and migration status.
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
    "checksum-mismatch":  "Migration checksum mismatch — do not ignore",
    "integrity-failed":   "Integrity check failed",
    "unavailable":        "Database unavailable",
    "initializing":       "Initializing",
}


def get_database_component_health(manager: "DatabaseManager | None") -> ComponentHealth:
    """Return ComponentHealth for the database. Safe — no paths, no IDs, no SQL."""
    if manager is None:
        return ComponentHealth(name="database", status="not-configured")

    db_status = manager.status
    health_status = _STATUS_TO_HEALTH.get(db_status, "unavailable")
    message = _STATUS_MESSAGES.get(db_status)

    # For healthy databases, add migration-available degraded state if pending
    if health_status == "healthy" and manager.schema_version < manager.latest_supported_version:
        health_status = "degraded"
        message = f"Migration available: v{manager.schema_version} → v{manager.latest_supported_version}"

    return ComponentHealth(name="database", status=health_status, message=message)
