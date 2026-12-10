"""
Migration v0014: deepseek-compatible-provider-integration — Step 42.
Additive. Creates sovereign_compatible_provider_endpoints and
sovereign_compatible_provider_model_allowlists.
Never stores plaintext credentials, reasoning content, prompts, or responses.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0014"]

VERSION = 14
NAME = "deepseek-compatible-provider-integration"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds compatible provider endpoints and model allowlists for Step 42."
AFFECTED_COMPONENTS = ["database", "providers", "compatible_providers"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_compatible_provider_endpoints (
    compatible_provider_id TEXT PRIMARY KEY,
    display_name           TEXT NOT NULL,
    base_url               TEXT NOT NULL,
    enabled                INTEGER NOT NULL DEFAULT 0,
    availability_state     TEXT NOT NULL DEFAULT 'not-configured',
    last_probe_at          TEXT,
    last_probe_error_code  TEXT,
    status                 TEXT NOT NULL DEFAULT 'active',
    revision               INTEGER NOT NULL DEFAULT 1,
    created_at             TEXT NOT NULL,
    updated_at             TEXT NOT NULL,
    archived_at            TEXT
);

CREATE INDEX IF NOT EXISTS idx_compatible_providers_status
    ON sovereign_compatible_provider_endpoints(status);

CREATE TABLE IF NOT EXISTS sovereign_compatible_provider_model_allowlists (
    allowlist_id           TEXT PRIMARY KEY,
    compatible_provider_id TEXT NOT NULL,
    model_id               TEXT NOT NULL,
    enabled                INTEGER NOT NULL DEFAULT 0,
    status                 TEXT NOT NULL DEFAULT 'active',
    created_at             TEXT NOT NULL,
    updated_at             TEXT NOT NULL,
    UNIQUE(compatible_provider_id, model_id),
    FOREIGN KEY (compatible_provider_id)
        REFERENCES sovereign_compatible_provider_endpoints(compatible_provider_id)
        ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_compatible_allowlist_provider
    ON sovereign_compatible_provider_model_allowlists(compatible_provider_id);
"""


def _checksum(sql: str) -> str:
    return hashlib.sha256(sql.strip().encode("utf-8")).hexdigest()


CHECKSUM: str = _checksum(_SQL)


def apply(conn: sqlite3.Connection) -> None:
    """Apply migration. Called within an open transaction."""
    conn.executescript(_SQL)


class _MigrationDefinition:
    version: int = VERSION
    name: str = NAME
    checksum: str = CHECKSUM
    risk_classification: str = RISK_CLASSIFICATION
    requires_backup: bool = REQUIRES_BACKUP
    minimum_application_version: str = MINIMUM_APPLICATION_VERSION
    summary: str = SUMMARY
    affected_components: list[str] = AFFECTED_COMPONENTS
    apply = staticmethod(apply)  # type: ignore[assignment]

    def __repr__(self) -> str:
        return f"<Migration v{self.version}: {self.name} [{self.risk_classification}]>"


MIGRATION_V0014 = _MigrationDefinition()
