"""
Migration v0015: provider-security-privacy-cost-controls — Step 43.
Additive. Creates normalized tables for credential metadata, privacy consents,
usage ledger, versioned pricing profiles, budget policies, metadata-only audit,
and global external gateway state.
Never stores encrypted or plaintext API-key values, prompts, or responses.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0015"]

VERSION = 15
NAME = "provider-security-privacy-cost-controls"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds provider security, privacy consent, usage ledger, pricing, budget, and audit tables for Step 43."
AFFECTED_COMPONENTS = ["database", "provider_security"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_provider_credential_metadata (
    credential_id      TEXT PRIMARY KEY,
    provider_id        TEXT NOT NULL,
    display_label      TEXT NOT NULL,
    storage_mode       TEXT NOT NULL,
    credential_state   TEXT NOT NULL,
    revision           INTEGER NOT NULL DEFAULT 1,
    created_at         TEXT NOT NULL,
    updated_at         TEXT NOT NULL,
    last_validated_at  TEXT,
    last_used_at       TEXT,
    failure_code       TEXT
);

CREATE INDEX IF NOT EXISTS idx_cred_meta_provider
    ON sovereign_provider_credential_metadata(provider_id);

CREATE TABLE IF NOT EXISTS sovereign_provider_privacy_consents (
    consent_id            TEXT PRIMARY KEY,
    provider_id           TEXT NOT NULL,
    session_id            TEXT,
    scope                 TEXT NOT NULL,
    data_categories_json  TEXT NOT NULL DEFAULT '[]',
    granted_at            TEXT NOT NULL,
    expires_at            TEXT,
    revision              INTEGER NOT NULL DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_privacy_consents_provider
    ON sovereign_provider_privacy_consents(provider_id, session_id);

CREATE TABLE IF NOT EXISTS sovereign_provider_usage_events (
    usage_event_id             TEXT PRIMARY KEY,
    provider_id                TEXT NOT NULL,
    provider_model_id          TEXT NOT NULL,
    request_kind               TEXT NOT NULL,
    session_id                 TEXT,
    request_started_at         TEXT NOT NULL,
    request_completed_at       TEXT,
    status                     TEXT NOT NULL,
    input_tokens               INTEGER,
    output_tokens              INTEGER,
    cached_input_tokens        INTEGER,
    reasoning_tokens           INTEGER,
    total_tokens               INTEGER,
    provider_reported          INTEGER NOT NULL DEFAULT 0,
    estimated_cost_minor_units INTEGER,
    currency                   TEXT,
    pricing_profile_id         TEXT,
    cost_confidence            TEXT NOT NULL DEFAULT 'unknown',
    failure_code               TEXT
);

CREATE INDEX IF NOT EXISTS idx_usage_events_provider_time
    ON sovereign_provider_usage_events(provider_id, request_started_at);

CREATE TABLE IF NOT EXISTS sovereign_provider_pricing_profiles (
    pricing_profile_id                     TEXT PRIMARY KEY,
    provider_id                            TEXT NOT NULL,
    provider_model_pattern                 TEXT NOT NULL,
    currency                               TEXT NOT NULL,
    input_cost_per_million_tokens          INTEGER NOT NULL,
    output_cost_per_million_tokens         INTEGER NOT NULL,
    cached_input_cost_per_million_tokens   INTEGER,
    reasoning_cost_per_million_tokens      INTEGER,
    effective_from                         TEXT NOT NULL,
    effective_until                        TEXT,
    source_label                           TEXT NOT NULL,
    status                                 TEXT NOT NULL DEFAULT 'active',
    revision                               INTEGER NOT NULL DEFAULT 1,
    created_at                             TEXT NOT NULL,
    updated_at                             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_provider_budget_policies (
    budget_policy_id          TEXT PRIMARY KEY,
    scope                     TEXT NOT NULL,
    provider_id               TEXT,
    provider_model_pattern    TEXT,
    currency                  TEXT NOT NULL,
    soft_limit_minor_units    INTEGER,
    hard_limit_minor_units    INTEGER,
    warning_threshold_percent INTEGER NOT NULL DEFAULT 80,
    reset_time_zone           TEXT NOT NULL DEFAULT 'UTC',
    unknown_cost_policy       TEXT NOT NULL DEFAULT 'confirm',
    enabled                   INTEGER NOT NULL DEFAULT 1,
    revision                  INTEGER NOT NULL DEFAULT 1,
    created_at                TEXT NOT NULL,
    updated_at                TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_provider_policy_audit (
    audit_id           TEXT PRIMARY KEY,
    event_type         TEXT NOT NULL,
    provider_id        TEXT,
    provider_model_id  TEXT,
    request_id         TEXT,
    detail_code        TEXT,
    created_at         TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_policy_audit_created
    ON sovereign_provider_policy_audit(created_at);

CREATE TABLE IF NOT EXISTS sovereign_external_gateway_state (
    state_id                    TEXT PRIMARY KEY,
    external_providers_enabled  INTEGER NOT NULL DEFAULT 0,
    privacy_policy_state        TEXT NOT NULL DEFAULT 'ask-before-external',
    emergency_stopped           INTEGER NOT NULL DEFAULT 0,
    max_concurrent_global       INTEGER NOT NULL DEFAULT 2,
    max_concurrent_per_provider INTEGER NOT NULL DEFAULT 1,
    max_queued_requests         INTEGER NOT NULL DEFAULT 20,
    revision                    INTEGER NOT NULL DEFAULT 1,
    updated_at                  TEXT NOT NULL
);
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


MIGRATION_V0015 = _MigrationDefinition()
