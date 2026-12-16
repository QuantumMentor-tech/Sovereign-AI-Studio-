"""
Domain models, vocabularies, and hard limits for Step 61:
Local Document Ingestion and Knowledge Collections.
"""
from __future__ import annotations

from datetime import datetime, timezone

KNOWLEDGE_POLICY_VERSION = "1.0.0"
NORMALIZATION_VERSION = "1.0.0"

MAX_SOURCE_BYTES = 50 * 1024 * 1024
MAX_SOURCES_PER_COLLECTION = 10_000
MAX_NORMALIZED_CHARS_PER_SOURCE = 10_000_000
MAX_SECTIONS_PER_SOURCE = 100_000
MAX_TABLES_PER_SOURCE = 10_000
MAX_SECTION_BYTES = 64 * 1024
MAX_CONCURRENT_INGESTION_JOBS = 2
MAX_JSON_DEPTH = 32
MAX_SPREADSHEET_ROWS = 50_000
MAX_SPREADSHEET_COLS = 200
MAX_ZIP_ENTRIES = 1_000
MAX_ZIP_UNCOMPRESSED_BYTES = 100 * 1024 * 1024

COLLECTION_SCOPES = frozenset({"project", "workspace", "private-user"})
COLLECTION_STATES = frozenset({"active", "archived", "deleting", "deleted", "invalid"})

SOURCE_TYPES = frozenset({
    "workspace-file",
    "artifact-record",
    "user-selected-local-file",
    "approved-browser-source-export",
    "approved-productivity-export",
    "manual-text",
})

PROHIBITED_SOURCE_TYPES = frozenset({
    "remote-url",
    "mailbox",
    "cloud-drive",
    "database",
    "repository-auto-scan",
    "workspace-auto-scan",
    "network-share",
})

SOURCE_STATES = frozenset({
    "registered",
    "validating",
    "ready",
    "ingesting",
    "ingested",
    "stale",
    "missing",
    "unsupported",
    "failed",
    "removed",
    "deleted",
    "invalid",
})

INGESTION_JOB_STATES = frozenset({
    "created",
    "validating",
    "queued",
    "parsing",
    "normalizing",
    "extracting",
    "persisting",
    "finalizing",
    "cancelling",
    "cancelled",
    "completed",
    "failed",
    "interrupted",
})

TERMINAL_INGESTION_STATES = frozenset({"cancelled", "completed", "failed", "interrupted"})

SUPPORTED_FORMATS = frozenset({
    "txt",
    "md",
    "html",
    "docx",
    "pdf",
    "csv",
    "tsv",
    "xlsx",
    "json",
    "jsonl",
    "xml",
    "eml",
})

DUPLICATE_STATES = frozenset({
    "exact-duplicate",
    "same-source-new-revision",
    "possible-duplicate",
    "unique",
    "unknown",
})

SECTION_TYPES = frozenset({
    "title",
    "heading",
    "paragraph-group",
    "list",
    "code-block",
    "table-summary",
    "spreadsheet-range",
    "json-record-group",
    "xml-element-group",
    "email-header",
    "email-body",
    "manual",
})


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
