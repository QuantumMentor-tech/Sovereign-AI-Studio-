"""
Migration v0034: embedding-vector-keyword-hybrid-search — Step 62.
Additive. Creates retrieval chunks, chunking profiles, embedding models/revisions/profiles,
float32 vector storage, index generations/states/jobs/events, keyword/vector/hybrid metadata,
search benchmarks, evaluation sets/queries/labels, and retrieval policy versions.
Never creates RAG answer or citation tables.
This migration MUST NOT be edited after release.
"""
from __future__ import annotations

import hashlib
import sqlite3

__all__ = ["MIGRATION_V0034"]

VERSION = 34
NAME = "embedding-vector-keyword-hybrid-search"
RISK_CLASSIFICATION = "additive"
REQUIRES_BACKUP = False
MINIMUM_APPLICATION_VERSION = "0.1.0"
SUMMARY = (
    "Adds retrieval chunks, chunking profiles, local embedding models/profiles, "
    "validated float32 vector storage, FTS5/keyword & hybrid index state, and benchmark tables for Step 62."
)
AFFECTED_COMPONENTS = ["database", "retrieval", "knowledge"]

_SQL = """\
CREATE TABLE IF NOT EXISTS sovereign_chunking_profiles (
    chunking_profile_id     TEXT PRIMARY KEY,
    display_name            TEXT NOT NULL,
    profile_version         TEXT NOT NULL,
    target_tokens           INTEGER NOT NULL DEFAULT 500,
    maximum_tokens          INTEGER NOT NULL DEFAULT 750,
    minimum_tokens          INTEGER NOT NULL DEFAULT 80,
    overlap_tokens          INTEGER NOT NULL DEFAULT 75,
    preserve_headings       INTEGER NOT NULL DEFAULT 1,
    preserve_code_blocks    INTEGER NOT NULL DEFAULT 1,
    preserve_tables         INTEGER NOT NULL DEFAULT 1,
    preserve_lists          INTEGER NOT NULL DEFAULT 1,
    format_rules_json       TEXT NOT NULL DEFAULT '{}',
    status                  TEXT NOT NULL DEFAULT 'active',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_retrieval_chunks (
    retrieval_chunk_id      TEXT PRIMARY KEY,
    knowledge_collection_id TEXT NOT NULL,
    project_id              TEXT,
    workspace_id            TEXT,
    source_id               TEXT NOT NULL,
    source_revision_id      TEXT NOT NULL,
    normalized_document_id  TEXT NOT NULL,
    section_id              TEXT,
    table_id                TEXT,
    chunk_index             INTEGER NOT NULL,
    chunk_type              TEXT NOT NULL,
    normalized_text         TEXT NOT NULL,
    token_estimate          INTEGER NOT NULL DEFAULT 0,
    token_confidence        TEXT NOT NULL DEFAULT 'estimated',
    character_count         INTEGER NOT NULL DEFAULT 0,
    source_locator_json     TEXT NOT NULL DEFAULT '{}',
    heading_path            TEXT NOT NULL DEFAULT '',
    metadata_json           TEXT NOT NULL DEFAULT '{}',
    content_digest          TEXT NOT NULL,
    chunking_profile_id     TEXT NOT NULL,
    chunking_profile_version TEXT NOT NULL,
    generation_id           TEXT NOT NULL,
    active                  INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_embedding_models (
    embedding_model_id      TEXT PRIMARY KEY,
    display_name            TEXT NOT NULL,
    adapter_id              TEXT NOT NULL,
    model_revision          TEXT NOT NULL,
    vector_dimension        INTEGER NOT NULL,
    maximum_input_tokens    INTEGER NOT NULL,
    tokenizer_id            TEXT NOT NULL,
    supported_pooling_json  TEXT NOT NULL DEFAULT '["mean-pooling"]',
    normalization_policy    TEXT NOT NULL DEFAULT 'l2',
    is_test_adapter         INTEGER NOT NULL DEFAULT 0,
    validated               INTEGER NOT NULL DEFAULT 0,
    user_approved           INTEGER NOT NULL DEFAULT 0,
    status                  TEXT NOT NULL DEFAULT 'registered',
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_embedding_model_revisions (
    model_revision_id       TEXT PRIMARY KEY,
    embedding_model_id      TEXT NOT NULL,
    model_revision          TEXT NOT NULL,
    vector_dimension        INTEGER NOT NULL,
    maximum_input_tokens    INTEGER NOT NULL,
    validated_at            TEXT,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_embedding_profiles (
    embedding_profile_id    TEXT PRIMARY KEY,
    embedding_model_id      TEXT NOT NULL,
    model_revision          TEXT NOT NULL,
    adapter_id              TEXT NOT NULL,
    adapter_version         TEXT NOT NULL,
    tokenizer_id            TEXT NOT NULL,
    pooling_strategy        TEXT NOT NULL DEFAULT 'mean-pooling',
    maximum_input_tokens    INTEGER NOT NULL,
    vector_dimension        INTEGER NOT NULL,
    vector_dtype            TEXT NOT NULL DEFAULT 'float32',
    normalize_vectors       INTEGER NOT NULL DEFAULT 1,
    batch_size              INTEGER NOT NULL DEFAULT 16,
    device_mode             TEXT NOT NULL DEFAULT 'cpu',
    hardware_requirements_json TEXT NOT NULL DEFAULT '{}',
    status                  TEXT NOT NULL DEFAULT 'active',
    revision                INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_embedding_vectors (
    vector_id               TEXT PRIMARY KEY,
    retrieval_chunk_id      TEXT NOT NULL,
    knowledge_collection_id TEXT NOT NULL,
    source_id               TEXT NOT NULL,
    source_revision_id      TEXT NOT NULL,
    embedding_profile_id    TEXT NOT NULL,
    generation_id           TEXT NOT NULL,
    vector_dimension        INTEGER NOT NULL,
    vector_dtype            TEXT NOT NULL DEFAULT 'float32',
    normalized              INTEGER NOT NULL DEFAULT 1,
    vector_blob             BLOB NOT NULL,
    vector_checksum         TEXT NOT NULL,
    active                  INTEGER NOT NULL DEFAULT 1,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_retrieval_index_generations (
    generation_id           TEXT PRIMARY KEY,
    knowledge_collection_id TEXT NOT NULL,
    chunking_profile_id     TEXT NOT NULL,
    embedding_profile_id    TEXT,
    status                  TEXT NOT NULL DEFAULT 'building',
    chunk_count             INTEGER NOT NULL DEFAULT 0,
    vector_count            INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL,
    activated_at            TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_retrieval_index_states (
    knowledge_collection_id TEXT PRIMARY KEY,
    active_generation_id    TEXT,
    chunking_profile_id     TEXT NOT NULL DEFAULT 'default-500',
    embedding_profile_id    TEXT,
    chunks_state            TEXT NOT NULL DEFAULT 'not-indexed',
    keyword_state           TEXT NOT NULL DEFAULT 'not-indexed',
    vectors_state           TEXT NOT NULL DEFAULT 'not-indexed',
    hybrid_state            TEXT NOT NULL DEFAULT 'not-indexed',
    chunk_count             INTEGER NOT NULL DEFAULT 0,
    vector_dimension        INTEGER NOT NULL DEFAULT 0,
    stale                   INTEGER NOT NULL DEFAULT 0,
    stale_reason            TEXT,
    last_completed_at       TEXT,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_retrieval_index_jobs (
    job_id                  TEXT PRIMARY KEY,
    knowledge_collection_id TEXT NOT NULL,
    generation_id           TEXT NOT NULL,
    job_type                TEXT NOT NULL DEFAULT 'index',
    state                   TEXT NOT NULL DEFAULT 'created',
    current_stage           TEXT NOT NULL DEFAULT 'created',
    chunks_created          INTEGER NOT NULL DEFAULT 0,
    vectors_created         INTEGER NOT NULL DEFAULT 0,
    error_message           TEXT,
    cancel_requested        INTEGER NOT NULL DEFAULT 0,
    created_at              TEXT NOT NULL,
    updated_at              TEXT NOT NULL,
    completed_at            TEXT
);

CREATE TABLE IF NOT EXISTS sovereign_retrieval_index_job_events (
    event_id                TEXT PRIMARY KEY,
    job_id                  TEXT NOT NULL,
    state                   TEXT NOT NULL,
    stage                   TEXT NOT NULL,
    message                 TEXT NOT NULL DEFAULT '',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_keyword_index_metadata (
    knowledge_collection_id TEXT PRIMARY KEY,
    engine                  TEXT NOT NULL DEFAULT 'fts5',
    fts5_available          INTEGER NOT NULL DEFAULT 1,
    indexed_chunk_count     INTEGER NOT NULL DEFAULT 0,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_vector_index_metadata (
    knowledge_collection_id TEXT PRIMARY KEY,
    embedding_profile_id    TEXT NOT NULL,
    vector_dimension        INTEGER NOT NULL,
    indexed_vector_count    INTEGER NOT NULL DEFAULT 0,
    updated_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_hybrid_search_profiles (
    hybrid_profile_id       TEXT PRIMARY KEY,
    fusion_algorithm        TEXT NOT NULL DEFAULT 'reciprocal-rank-fusion',
    fusion_version          TEXT NOT NULL DEFAULT '1.0.0',
    keyword_weight          REAL NOT NULL DEFAULT 1.0,
    vector_weight           REAL NOT NULL DEFAULT 1.0,
    fusion_constant         INTEGER NOT NULL DEFAULT 60,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_search_benchmarks (
    benchmark_id            TEXT PRIMARY KEY,
    knowledge_collection_id TEXT NOT NULL,
    retrieval_mode          TEXT NOT NULL,
    query_count             INTEGER NOT NULL DEFAULT 0,
    indexing_throughput_cps REAL NOT NULL DEFAULT 0.0,
    embedding_throughput_cps REAL NOT NULL DEFAULT 0.0,
    avg_latency_ms          REAL NOT NULL DEFAULT 0.0,
    precision_at_k          REAL,
    recall_at_k             REAL,
    mrr                     REAL,
    ndcg                    REAL,
    status                  TEXT NOT NULL DEFAULT 'completed',
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_search_evaluation_sets (
    eval_set_id             TEXT PRIMARY KEY,
    knowledge_collection_id TEXT NOT NULL,
    name                    TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_search_evaluation_queries (
    eval_query_id           TEXT PRIMARY KEY,
    eval_set_id             TEXT NOT NULL,
    query_text              TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sovereign_search_evaluation_labels (
    eval_label_id           TEXT PRIMARY KEY,
    eval_query_id           TEXT NOT NULL,
    expected_source_id      TEXT NOT NULL,
    relevance_grade         INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS sovereign_retrieval_policy_versions (
    policy_version_id       TEXT PRIMARY KEY,
    version                 TEXT NOT NULL,
    created_at              TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ret_chunks_col_act
    ON sovereign_retrieval_chunks(knowledge_collection_id, active, source_revision_id);
CREATE INDEX IF NOT EXISTS idx_ret_vecs_col_act
    ON sovereign_embedding_vectors(knowledge_collection_id, active, embedding_profile_id);
CREATE INDEX IF NOT EXISTS idx_ret_jobs_col
    ON sovereign_retrieval_index_jobs(knowledge_collection_id, state);
"""

CHECKSUM = hashlib.sha256(_SQL.encode("utf-8")).hexdigest()


def apply(conn: sqlite3.Connection) -> None:
    """Apply migration. Called within an open transaction."""
    conn.executescript(_SQL)
    # Create FTS5 virtual table for local keyword search when supported
    conn.execute(
        """
        CREATE VIRTUAL TABLE IF NOT EXISTS sovereign_retrieval_chunks_fts USING fts5(
            retrieval_chunk_id UNINDEXED,
            knowledge_collection_id UNINDEXED,
            normalized_text,
            heading_path,
            source_title,
            tokenize='unicode61'
        );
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


MIGRATION_V0034 = _MigrationDefinition()
