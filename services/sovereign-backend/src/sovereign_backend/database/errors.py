"""
Database safe error codes — Step 25.
Stable codes for taxonomy integration. No raw SQL. No paths.
"""
from typing import Final

__all__ = [
    "ERR_DATABASE_NOT_CONFIGURED",
    "ERR_DATABASE_MIGRATION_REQUIRED",
    "ERR_DATABASE_SCHEMA_TOO_NEW",
    "ERR_DATABASE_MIGRATION_CHECKSUM_MISMATCH",
    "ERR_DATABASE_INTEGRITY_FAILED",
    "ERR_DATABASE_UNAVAILABLE",
    "ERR_DATABASE_WRITE_FAILED",
    "get_database_safe_message",
]

ERR_DATABASE_NOT_CONFIGURED: Final[str] = "database_not_configured"
ERR_DATABASE_MIGRATION_REQUIRED: Final[str] = "database_migration_required"
ERR_DATABASE_SCHEMA_TOO_NEW: Final[str] = "database_schema_too_new"
ERR_DATABASE_MIGRATION_CHECKSUM_MISMATCH: Final[str] = "database_migration_checksum_mismatch"
ERR_DATABASE_INTEGRITY_FAILED: Final[str] = "database_integrity_failed"
ERR_DATABASE_UNAVAILABLE: Final[str] = "database_unavailable"
ERR_DATABASE_WRITE_FAILED: Final[str] = "database_write_failed"
# Step 29 governance codes
ERR_DATABASE_MIGRATION_IN_PROGRESS: Final[str] = "database_migration_in_progress"
ERR_DATABASE_MIGRATION_FAILED: Final[str] = "database_migration_failed"
ERR_DATABASE_MIGRATION_PLAN_INVALID: Final[str] = "database_migration_plan_invalid"
ERR_DATABASE_MIGRATION_BACKUP_REQUIRED: Final[str] = "database_migration_backup_required"
ERR_DATABASE_MIGRATION_NOT_PERMITTED: Final[str] = "database_migration_not_permitted"
ERR_DATABASE_SCHEMA_STATE_INCONSISTENT: Final[str] = "database_schema_state_inconsistent"
ERR_DATABASE_SCHEMA_FINGERPRINT_MISMATCH: Final[str] = "database_schema_fingerprint_mismatch"

_MESSAGES: dict[str, str] = {
    ERR_DATABASE_NOT_CONFIGURED:             "Database is not configured.",
    ERR_DATABASE_MIGRATION_REQUIRED:         "Database schema is outdated. Run: sovereign-backend database migrate",
    ERR_DATABASE_SCHEMA_TOO_NEW:             "Database schema version is newer than this application supports. Upgrade the application.",
    ERR_DATABASE_MIGRATION_CHECKSUM_MISMATCH:"Database migration checksum does not match. The migration history may be corrupted.",
    ERR_DATABASE_INTEGRITY_FAILED:           "Database integrity check failed. Recovery is required.",
    ERR_DATABASE_UNAVAILABLE:               "Database is unavailable.",
    ERR_DATABASE_WRITE_FAILED:              "A database write operation failed.",
}


def get_database_safe_message(code: str) -> str:
    return _MESSAGES.get(code, "A database error occurred.")
