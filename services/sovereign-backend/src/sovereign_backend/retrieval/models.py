"""
Domain models, vocabularies, and hard limits for Step 62:
Embedding, Vector, Keyword, and Hybrid Search.
"""
from __future__ import annotations

from datetime import datetime, timezone

RETRIEVAL_POLICY_VERSION = "1.0.0"
CHUNKING_IMPLEMENTATION_VERSION = "1.0.0"
HYBRID_FUSION_VERSION = "1.0.0"

RETRIEVAL_MODES = frozenset({"keyword", "vector", "hybrid"})
DEFAULT_RETRIEVAL_MODE = "hybrid"

CHUNK_TYPES = frozenset({
    "narrative",
    "code",
    "list",
    "table",
    "spreadsheet-range",
    "structured-record",
    "email-header",
    "email-body",
    "metadata",
})

TOKEN_ESTIMATION_CONFIDENCE = frozenset({
    "exact-tokenizer",
    "compatible-tokenizer",
    "estimated",
    "unknown",
})

POOLING_STRATEGIES = frozenset({"model-native", "mean-pooling", "cls-token", "last-token"})
INDEX_STATES = frozenset({
    "not-indexed",
    "indexing",
    "ready",
    "partially-ready",
    "stale",
    "rebuilding",
    "cancelling",
    "cancelled",
    "failed",
    "invalid",
})
INDEX_JOB_STATES = frozenset({
    "created",
    "validating",
    "chunking",
    "keyword-indexing",
    "embedding",
    "vector-persisting",
    "verifying",
    "finalizing",
    "cancelling",
    "cancelled",
    "completed",
    "failed",
    "interrupted",
})
TERMINAL_INDEX_JOB_STATES = frozenset({"cancelled", "completed", "failed", "interrupted"})

MAX_QUERY_LENGTH = 2_000
DEFAULT_TOP_K = 10
MAX_TOP_K = 100
MAX_SELECTED_COLLECTIONS = 20
DEFAULT_SEARCH_TIMEOUT_SECONDS = 10
MAX_SEARCH_TIMEOUT_SECONDS = 30
DEFAULT_RRF_K = 60


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
