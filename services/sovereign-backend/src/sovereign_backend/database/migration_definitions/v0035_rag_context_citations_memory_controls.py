"""
Migration v0035: rag-context-citations-memory-controls — Step 63.
Additive. Creates RAG settings, runs, run events, retrieval requests, context blocks,
evidence blocks, claims, citations, claim-citations, validation results, transfer previews,
memory selections, source selections, exports, and policy versions.
Never duplicates source content or stores raw query/answer text in general RAG history.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0035"]

VERSION = 35
NAME = "rag-context-citations-memory-controls"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds grounded RAG orchestration, context blocks, isolated evidence blocks, "
    "claims, citations, validation results, external-transfer previews, and memory/source controls for Step 63."
)
AFFECTED_COMPONENTS = ["database", "rag", "memory", "retrieval"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_rag_settings (
    settings_id             TEXT PRIMARY KEY,
    default_rag_mode        TEXT NOT NULL DEFAULT 'manual',
    allow_query_rewriting   INTEGER NOT NULL DEFAULT 0,
    allow_external_transfer INTEGER NOT NULL DEFAULT 0,
    max_evidence_budget_ratio REAL NOT NULL DEFAULT 0.50,
    hard_evidence_budget_ratio REAL NOT NULL DEFAULT 0.60,
    revision                INTEGER NOT NULL DEFAULT 1,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_runs (
    rag_run_id              TEXT PRIMARY KEY,
    session_id              TEXT,
    task_request_id         TEXT,
    project_id              TEXT,
    workspace_id            TEXT,
    rag_mode                TEXT NOT NULL DEFAULT 'manual',
    retrieval_mode          TEXT NOT NULL DEFAULT 'hybrid',
    collection_count        INTEGER NOT NULL DEFAULT 0,
    source_count            INTEGER NOT NULL DEFAULT 0,
    evidence_count          INTEGER NOT NULL DEFAULT 0,
    memory_count            INTEGER NOT NULL DEFAULT 0,
    target_kind             TEXT NOT NULL DEFAULT 'local',
    target_id               TEXT NOT NULL DEFAULT 'local-grounded',
    state                   TEXT NOT NULL DEFAULT 'created',
    duration_ms             REAL NOT NULL DEFAULT 0.0,
    citation_count          INTEGER NOT NULL DEFAULT 0,
    unsupported_claim_count INTEGER NOT NULL DEFAULT 0,
    warning_count           INTEGER NOT NULL DEFAULT 0,
    answer_summary_digest   TEXT NOT NULL DEFAULT '',
    created_at              TEXT NOT NULL,
    completed_at            TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_rag_run_events (
    event_id                TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    state                   TEXT NOT NULL,
    message                 TEXT NOT NULL DEFAULT '',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_retrieval_requests (
    retrieval_request_id    TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    retrieval_mode          TEXT NOT NULL,
    collection_count        INTEGER NOT NULL DEFAULT 0,
    top_k                   INTEGER NOT NULL DEFAULT 20,
    maximum_sources         INTEGER NOT NULL DEFAULT 3,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_context_blocks (
    context_block_id        TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    block_type              TEXT NOT NULL,
    source_reference        TEXT NOT NULL,
    trust_level             TEXT NOT NULL,
    token_estimate          INTEGER NOT NULL DEFAULT 0,
    priority                INTEGER NOT NULL DEFAULT 3,
    inclusion_reason        TEXT NOT NULL,
    content_digest          TEXT NOT NULL,
    position                INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_evidence_blocks (
    evidence_block_id       TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    retrieval_chunk_id      TEXT NOT NULL,
    collection_id           TEXT NOT NULL,
    source_id               TEXT NOT NULL,
    source_revision_id      TEXT NOT NULL,
    source_title            TEXT NOT NULL,
    source_format           TEXT NOT NULL,
    heading_path            TEXT NOT NULL DEFAULT '',
    source_locator_json     TEXT NOT NULL DEFAULT '{}',
    evidence_text           TEXT NOT NULL,
    content_digest          TEXT NOT NULL,
    retrieval_mode          TEXT NOT NULL,
    retrieval_rank          INTEGER NOT NULL,
    retrieval_scores_json   TEXT NOT NULL DEFAULT '{}',
    freshness_state         TEXT NOT NULL DEFAULT 'current',
    sensitivity             TEXT NOT NULL DEFAULT 'internal',
    injection_state         TEXT NOT NULL DEFAULT 'none',
    included                INTEGER NOT NULL DEFAULT 1,
    exclusion_reason        TEXT,
    token_estimate          INTEGER NOT NULL DEFAULT 0,
    selected_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_claims (
    claim_id                TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    claim_text              TEXT NOT NULL,
    claim_type              TEXT NOT NULL,
    support_state           TEXT NOT NULL,
    confidence              TEXT NOT NULL DEFAULT 'medium'
);

CREATE TABLE IF NOT EXISTS sovereign_rag_citations (
    citation_id             TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    citation_label          TEXT NOT NULL,
    source_id               TEXT NOT NULL,
    source_revision_id      TEXT NOT NULL,
    retrieval_chunk_id      TEXT NOT NULL,
    source_title            TEXT NOT NULL,
    source_locator_json     TEXT NOT NULL DEFAULT '{}',
    evidence_block_id       TEXT NOT NULL,
    excerpt_digest          TEXT NOT NULL,
    freshness_state         TEXT NOT NULL DEFAULT 'current',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_claim_citations (
    id                      TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    claim_id                TEXT NOT NULL,
    citation_id             TEXT NOT NULL,
    citation_label          TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_validation_results (
    validation_id           TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    valid                   INTEGER NOT NULL DEFAULT 1,
    citation_count          INTEGER NOT NULL DEFAULT 0,
    unsupported_claim_count INTEGER NOT NULL DEFAULT 0,
    contradiction_count     INTEGER NOT NULL DEFAULT 0,
    warnings_json           TEXT NOT NULL DEFAULT '[]',
    errors_json             TEXT NOT NULL DEFAULT '[]',
    validated_at            TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_transfer_previews (
    preview_id              TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    provider                TEXT NOT NULL,
    model                   TEXT NOT NULL,
    source_count            INTEGER NOT NULL DEFAULT 0,
    evidence_count          INTEGER NOT NULL DEFAULT 0,
    memory_categories_json  TEXT NOT NULL DEFAULT '[]',
    sensitivity             TEXT NOT NULL DEFAULT 'internal',
    approx_chars            INTEGER NOT NULL DEFAULT 0,
    approx_tokens           INTEGER NOT NULL DEFAULT 0,
    estimated_cost_usd      REAL NOT NULL DEFAULT 0.0,
    redaction_results_json  TEXT NOT NULL DEFAULT '[]',
    blocked_content_json    TEXT NOT NULL DEFAULT '[]',
    evidence_digest         TEXT NOT NULL,
    status                  TEXT NOT NULL DEFAULT 'pending',
    expires_at              TEXT NOT NULL,
    decided_at              TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_memory_selections (
    selection_id            TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    memory_source           TEXT NOT NULL,
    memory_id               TEXT NOT NULL,
    included                INTEGER NOT NULL DEFAULT 1,
    reason                  TEXT NOT NULL,
    token_estimate          INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS sovereign_rag_source_selections (
    selection_id            TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    collection_id           TEXT NOT NULL,
    source_id               TEXT,
    selection_mode          TEXT NOT NULL,
    included                INTEGER NOT NULL DEFAULT 1,
    reason                  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_exports (
    export_id               TEXT PRIMARY KEY,
    rag_run_id              TEXT NOT NULL,
    export_format           TEXT NOT NULL,
    citation_count          INTEGER NOT NULL DEFAULT 0,
    content_digest          TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_rag_policy_versions (
    policy_version_id       TEXT PRIMARY KEY,
    version                 TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_rag_runs_sess
    ON sovereign_rag_runs(session_id, project_id, state);
CREATE INDEX IF NOT EXISTS idx_rag_ev_run
    ON sovereign_rag_evidence_blocks(rag_run_id, included);
CREATE INDEX IF NOT EXISTS idx_rag_cit_run
    ON sovereign_rag_citations(rag_run_id, citation_label);
"""

CHECKSUM = hashlib.sha256(_SQL.encode("utf-8")).hexdigest()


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


MIGRATION_V0035 = _MigrationDefinition()
