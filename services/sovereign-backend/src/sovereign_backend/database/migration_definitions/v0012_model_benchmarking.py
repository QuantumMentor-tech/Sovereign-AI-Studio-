"""
Migration v0012: model-benchmarking-resource-estimation — Step 37.
Additive. Creates sovereign_benchmark_runs, sovereign_benchmark_results,
and sovereign_resource_calibrations.
Never stores benchmark prompts, generated output, or hardware identifiers.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0012"]

VERSION = 12
NAME = "model-benchmarking-resource-estimation"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds model benchmarking runs, statistical results, and resource calibration tables for Step 37."
AFFECTED_COMPONENTS = ["database", "benchmarking"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_benchmark_runs (
    benchmark_run_id               TEXT PRIMARY KEY,
    model_id                       TEXT NOT NULL,
    model_variant_id               TEXT,
    model_profile_id               TEXT NOT NULL,
    runtime_adapter_id             TEXT NOT NULL,
    benchmark_suite                TEXT NOT NULL,
    benchmark_definition_version   TEXT NOT NULL,
    state                          TEXT NOT NULL,
    profile_revision               INTEGER NOT NULL,
    model_metadata_revision        INTEGER,
    resource_tier                  TEXT,
    logical_core_bucket            TEXT,
    memory_bucket                  TEXT,
    compute_backend_hint           TEXT,
    runtime_version                TEXT,
    application_version            TEXT,
    database_schema_version        INTEGER,
    started_at                     TEXT NOT NULL,
    completed_at                   TEXT,
    failure_code                   TEXT,
    revision                       INTEGER NOT NULL DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_benchmark_runs_model
    ON sovereign_benchmark_runs(model_id);
CREATE INDEX IF NOT EXISTS idx_benchmark_runs_profile
    ON sovereign_benchmark_runs(model_profile_id);
CREATE INDEX IF NOT EXISTS idx_benchmark_runs_suite
    ON sovereign_benchmark_runs(benchmark_suite);
CREATE INDEX IF NOT EXISTS idx_benchmark_runs_state
    ON sovereign_benchmark_runs(state);
CREATE INDEX IF NOT EXISTS idx_benchmark_runs_adapter
    ON sovereign_benchmark_runs(runtime_adapter_id);
CREATE INDEX IF NOT EXISTS idx_benchmark_runs_started
    ON sovereign_benchmark_runs(started_at);

CREATE TABLE IF NOT EXISTS sovereign_benchmark_results (
    benchmark_result_id            TEXT PRIMARY KEY,
    benchmark_run_id               TEXT NOT NULL,
    metric_name                    TEXT NOT NULL,
    metric_value                   REAL,
    metric_unit                    TEXT NOT NULL,
    confidence                     TEXT NOT NULL,
    sample_count                   INTEGER NOT NULL,
    minimum_value                  REAL,
    maximum_value                  REAL,
    mean_value                     REAL,
    median_value                   REAL,
    standard_deviation             REAL,
    warning_codes_json             TEXT NOT NULL DEFAULT '[]',
    created_at                     TEXT NOT NULL,
    FOREIGN KEY (benchmark_run_id)
        REFERENCES sovereign_benchmark_runs(benchmark_run_id)
        ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_benchmark_results_run
    ON sovereign_benchmark_results(benchmark_run_id);

CREATE TABLE IF NOT EXISTS sovereign_resource_calibrations (
    calibration_id                 TEXT PRIMARY KEY,
    model_profile_id               TEXT NOT NULL,
    profile_revision               INTEGER NOT NULL,
    benchmark_run_id               TEXT NOT NULL,
    estimate_version               TEXT NOT NULL,
    predicted_peak_memory_bytes    INTEGER,
    observed_peak_memory_bytes     INTEGER,
    calibrated_minimum_bytes       INTEGER,
    calibrated_recommended_bytes   INTEGER,
    calibration_ratio              REAL,
    confidence                     TEXT NOT NULL,
    sample_count                   INTEGER NOT NULL,
    created_at                     TEXT NOT NULL,
    expires_at                     TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_resource_calibrations_profile
    ON sovereign_resource_calibrations(model_profile_id, created_at);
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


MIGRATION_V0012 = _MigrationDefinition()
