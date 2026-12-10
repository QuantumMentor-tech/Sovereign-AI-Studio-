"""
Migration v0011: streaming-generation-controls — Step 36.
Additive. Adds streaming metadata columns to sovereign_session_generation_runs
and creates sovereign_generation_stream_metadata.
Never persists deltas or partial output.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0011"]

VERSION = 11
NAME = "streaming-generation-controls"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds streaming generation metadata table and run metrics columns for Step 36."
AFFECTED_COMPONENTS = ["database", "generation_streaming"]

_SQL = """\
ALTER TABLE sovereign_session_generation_runs
    ADD COLUMN time_to_first_token_ms INTEGER;

ALTER TABLE sovereign_session_generation_runs
    ADD COLUMN tokens_per_second REAL;

ALTER TABLE sovereign_session_generation_runs
    ADD COLUMN output_character_count INTEGER;

CREATE TABLE IF NOT EXISTS sovereign_generation_stream_metadata (
    generation_run_id       TEXT PRIMARY KEY,
    latest_sequence         INTEGER NOT NULL DEFAULT 0,
    time_to_first_token_ms  INTEGER,
    tokens_per_second       REAL,
    generated_token_count   INTEGER,
    output_character_count  INTEGER NOT NULL DEFAULT 0,
    stream_status           TEXT NOT NULL,
    stream_started_at       TEXT,
    stream_completed_at     TEXT
);

CREATE INDEX IF NOT EXISTS idx_generation_stream_status
    ON sovereign_generation_stream_metadata(stream_status);
"""


def _checksum(sql: str) -> str:
    return hashlib.sha256(sql.strip().encode("utf-8")).hexdigest()


CHECKSUM: str = _checksum(_SQL)


def apply(conn: sqlite3.Connection) -> None:
    """Apply migration. Called within an open transaction."""
    existing_cols = {
        r[1]
        for r in conn.execute("PRAGMA table_info(sovereign_session_generation_runs)").fetchall()
    }
    for col_name, col_type in (
        ("time_to_first_token_ms", "INTEGER"),
        ("tokens_per_second", "REAL"),
        ("output_character_count", "INTEGER"),
    ):
        if col_name not in existing_cols:
            conn.execute(
                f"ALTER TABLE sovereign_session_generation_runs ADD COLUMN {col_name} {col_type}"
            )
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS sovereign_generation_stream_metadata (
            generation_run_id       TEXT PRIMARY KEY,
            latest_sequence         INTEGER NOT NULL DEFAULT 0,
            time_to_first_token_ms  INTEGER,
            tokens_per_second       REAL,
            generated_token_count   INTEGER,
            output_character_count  INTEGER NOT NULL DEFAULT 0,
            stream_status           TEXT NOT NULL,
            stream_started_at       TEXT,
            stream_completed_at     TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_generation_stream_status
            ON sovereign_generation_stream_metadata(stream_status);
        """
    )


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


MIGRATION_V0011 = _MigrationDefinition()
