"""
Migration v0009: quantization-and-model-profiles — Step 34.
Additive. Creates model families, variants, profiles, and recommendation tables.
requires_backup: false (additive only).
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0009"]

VERSION = 9
NAME = "quantization-and-model-profiles"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds model families, variants, profiles, and recommendations for Step 34."
AFFECTED_COMPONENTS = ["database", "model_profiles"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_model_families (
    family_id       TEXT PRIMARY KEY,
    project_id      TEXT NOT NULL,
    name            TEXT NOT NULL,
    description     TEXT,
    architecture_hint TEXT,
    parameter_count INTEGER,
    revision        INTEGER NOT NULL DEFAULT 1,
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_model_variants (
    variant_id                  TEXT PRIMARY KEY,
    family_id                   TEXT,
    model_id                    TEXT NOT NULL UNIQUE,
    quantization                TEXT NOT NULL DEFAULT 'unknown',
    quantization_original_label TEXT,
    quantization_confidence     TEXT NOT NULL DEFAULT 'unknown',
    runtime_compatibility_json  TEXT NOT NULL DEFAULT '[]',
    revision                    INTEGER NOT NULL DEFAULT 1,
    created_at                  TEXT NOT NULL,
    updated_at                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_model_profiles (
    profile_id                  TEXT PRIMARY KEY,
    model_id                    TEXT NOT NULL,
    name                        TEXT NOT NULL,
    description                 TEXT,
    runtime_adapter_id          TEXT NOT NULL,
    compute_mode                TEXT NOT NULL DEFAULT 'automatic',
    context_size                INTEGER NOT NULL DEFAULT 2048,
    cpu_threads                 INTEGER NOT NULL DEFAULT 4,
    batch_size                  INTEGER NOT NULL DEFAULT 512,
    gpu_offload_layers          INTEGER NOT NULL DEFAULT 0,
    memory_map_enabled          INTEGER NOT NULL DEFAULT 1,
    memory_lock_enabled         INTEGER NOT NULL DEFAULT 0,
    execution_timeout_seconds   INTEGER NOT NULL DEFAULT 120,
    status                      TEXT NOT NULL DEFAULT 'active',
    is_default                  INTEGER NOT NULL DEFAULT 0,
    revision                    INTEGER NOT NULL DEFAULT 1,
    created_at                  TEXT NOT NULL,
    updated_at                  TEXT NOT NULL,
    archived_at                 TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_model_profile_recommendations (
    recommendation_id           TEXT PRIMARY KEY,
    model_id                    TEXT NOT NULL,
    profile_basis_revision      INTEGER,
    hardware_snapshot_revision  INTEGER,
    resource_tier               TEXT,
    recommendation_json         TEXT NOT NULL DEFAULT '{}',
    created_at                  TEXT NOT NULL,
    expires_at                  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_model_variants_family
    ON sovereign_model_variants(family_id);

CREATE INDEX IF NOT EXISTS idx_model_profiles_model
    ON sovereign_model_profiles(model_id);

CREATE INDEX IF NOT EXISTS idx_model_profiles_default
    ON sovereign_model_profiles(model_id, is_default);

CREATE INDEX IF NOT EXISTS idx_recommendations_model
    ON sovereign_model_profile_recommendations(model_id);

CREATE INDEX IF NOT EXISTS idx_families_project
    ON sovereign_model_families(project_id);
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


MIGRATION_V0009 = _MigrationDefinition()
