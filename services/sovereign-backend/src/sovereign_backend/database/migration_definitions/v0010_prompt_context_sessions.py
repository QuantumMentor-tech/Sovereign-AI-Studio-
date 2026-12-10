"""
Migration v0010: prompt-context-session-management — Step 35.
Additive. Creates prompt templates, generation presets, generation sessions,
session messages, and session generation run tables.
requires_backup: false (additive only).
This migration MUST NOT be edited after release.
"""
from __future__ import annotations
import hashlib
import sqlite3

__all__ = ["MIGRATION_V0010"]

VERSION = 10
NAME = "prompt-context-session-management"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = "Adds prompt templates, generation presets, local generation sessions, messages, and generation run metadata for Step 35."
AFFECTED_COMPONENTS = [
    "database",
    "prompt_templates",
    "generation_presets",
    "generation_sessions",
]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_prompt_templates (
    template_id     TEXT PRIMARY KEY,
    project_id      TEXT NOT NULL,
    workspace_id    TEXT,
    name            TEXT NOT NULL,
    description     TEXT,
    template_kind   TEXT NOT NULL,
    content         TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'active',
    revision        INTEGER NOT NULL DEFAULT 1,
    created_at      TEXT NOT NULL,
    updated_at      TEXT NOT NULL,
    archived_at     TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_generation_presets (
    preset_id           TEXT PRIMARY KEY,
    project_id          TEXT NOT NULL,
    workspace_id        TEXT,
    name                TEXT NOT NULL,
    description         TEXT,
    temperature         REAL NOT NULL DEFAULT 0.7,
    top_p               REAL NOT NULL DEFAULT 0.9,
    top_k               INTEGER NOT NULL DEFAULT 40,
    repetition_penalty  REAL NOT NULL DEFAULT 1.1,
    maximum_new_tokens  INTEGER NOT NULL DEFAULT 512,
    seed                INTEGER,
    stop_sequences_json TEXT NOT NULL DEFAULT '[]',
    status              TEXT NOT NULL DEFAULT 'active',
    revision            INTEGER NOT NULL DEFAULT 1,
    created_at          TEXT NOT NULL,
    updated_at          TEXT NOT NULL,
    archived_at         TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_generation_sessions (
    session_id            TEXT PRIMARY KEY,
    project_id            TEXT NOT NULL,
    workspace_id          TEXT,
    model_id              TEXT NOT NULL,
    model_profile_id      TEXT NOT NULL,
    title                 TEXT NOT NULL DEFAULT 'Untitled Session',
    system_instruction    TEXT,
    prompt_template_id    TEXT,
    generation_preset_id  TEXT,
    context_strategy      TEXT NOT NULL DEFAULT 'automatic-window',
    status                TEXT NOT NULL DEFAULT 'active',
    revision              INTEGER NOT NULL DEFAULT 1,
    created_at            TEXT NOT NULL,
    updated_at            TEXT NOT NULL,
    archived_at           TEXT,
    last_message_at       TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_session_messages (
    message_id                TEXT PRIMARY KEY,
    session_id                TEXT NOT NULL,
    role                      TEXT NOT NULL,
    content                   TEXT NOT NULL,
    sequence_number           INTEGER NOT NULL,
    status                    TEXT NOT NULL DEFAULT 'committed',
    generation_run_id         TEXT,
    token_estimate            INTEGER NOT NULL DEFAULT 0,
    token_estimate_confidence TEXT NOT NULL DEFAULT 'inferred',
    created_at                TEXT NOT NULL,
    updated_at                TEXT NOT NULL,
    UNIQUE(session_id, sequence_number)
);

CREATE TABLE IF NOT EXISTS sovereign_session_generation_runs (
    generation_run_id       TEXT PRIMARY KEY,
    session_id              TEXT NOT NULL,
    user_message_id         TEXT NOT NULL,
    assistant_message_id    TEXT,
    model_id                TEXT NOT NULL,
    model_profile_id        TEXT NOT NULL,
    generation_preset_id    TEXT,
    status                  TEXT NOT NULL,
    finish_reason           TEXT,
    estimated_input_tokens  INTEGER,
    generated_token_count   INTEGER,
    duration_ms             INTEGER,
    failure_code            TEXT,
    created_at              TEXT NOT NULL,
    completed_at            TEXT
);

CREATE INDEX IF NOT EXISTS idx_prompt_templates_project
    ON sovereign_prompt_templates(project_id, status);

CREATE INDEX IF NOT EXISTS idx_generation_presets_project
    ON sovereign_generation_presets(project_id, status);

CREATE INDEX IF NOT EXISTS idx_generation_sessions_project
    ON sovereign_generation_sessions(project_id, status, updated_at);

CREATE INDEX IF NOT EXISTS idx_session_messages_session
    ON sovereign_session_messages(session_id, sequence_number);

CREATE INDEX IF NOT EXISTS idx_session_runs_session
    ON sovereign_session_generation_runs(session_id, created_at);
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


MIGRATION_V0010 = _MigrationDefinition()
