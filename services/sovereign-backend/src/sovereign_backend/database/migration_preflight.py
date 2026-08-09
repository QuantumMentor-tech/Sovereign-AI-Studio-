"""
Migration preflight checks — Step 29.
Read-only validation before any migration is applied.
Raises MigrationError on blocking conditions.
"""
from __future__ import annotations
import logging
from pathlib import Path

from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION, MigrationError
from sovereign_backend.database.errors import (
    ERR_DATABASE_SCHEMA_TOO_NEW,
    ERR_DATABASE_MIGRATION_CHECKSUM_MISMATCH,
    ERR_DATABASE_MIGRATION_BACKUP_REQUIRED,
)

__all__ = [
    "run_preflight",
    "ERR_DATABASE_MIGRATION_BACKUP_REQUIRED",
]

logger = logging.getLogger(__name__)

# Add missing error code constant
ERR_DATABASE_MIGRATION_BACKUP_REQUIRED = "database_migration_backup_required"


def run_preflight(
    db_path: Path,
    busy_timeout_ms: int = 5000,
    verified_backup_available: bool = False,
) -> list[int]:
    """
    Run all preflight checks. Returns list of pending migration versions.
    Raises MigrationError on any blocking condition.
    """
    known_by_version = {m.version: m for m in ALL_MIGRATIONS}

    with open_connection(db_path, busy_timeout_ms=busy_timeout_ms) as conn:
        rows = conn.execute(
            "SELECT version, checksum FROM sovereign_schema_migrations ORDER BY version ASC"
        ).fetchall()

    applied_versions = [r[0] for r in rows]
    applied_by_version = {r[0]: r[1] for r in rows}

    # 1. Check for future schema
    max_applied = max(applied_versions) if applied_versions else 0
    if max_applied > LATEST_VERSION:
        raise MigrationError(
            ERR_DATABASE_SCHEMA_TOO_NEW,
            f"Database schema v{max_applied} is newer than supported (max: {LATEST_VERSION}).",
        )

    # 2. Recalculate and verify checksums
    for version, stored_checksum in applied_by_version.items():
        if version in known_by_version:
            expected = known_by_version[version].checksum
            if stored_checksum != expected:
                raise MigrationError(
                    ERR_DATABASE_MIGRATION_CHECKSUM_MISMATCH,
                    f"Migration v{version} checksum mismatch. Database may have been modified.",
                )

    # 3. Determine pending
    pending_versions = sorted(v for v in known_by_version if v not in applied_by_version)

    # 4. Check backup requirements for pending migrations
    for v in pending_versions:
        m = known_by_version[v]
        risk = getattr(m, "risk_classification", "additive")
        requires_backup = getattr(m, "requires_backup", False)
        if risk == "destructive":
            raise MigrationError(
                "database_migration_not_permitted",
                f"Migration v{v} is destructive and cannot be auto-applied.",
            )
        if requires_backup and not verified_backup_available:
            raise MigrationError(
                ERR_DATABASE_MIGRATION_BACKUP_REQUIRED,
                f"Migration v{v} requires a verified backup before application.",
            )

    return pending_versions
