"""
Domain models, vocabularies, and hard limits for Step 63:
RAG Context Assembly, Citations, and Memory Controls.
"""
from __future__ import annotations

from datetime import datetime, timezone

RAG_POLICY_VERSION = "1.0.0"

RAG_MODES = frozenset({
    "disabled",
    "manual",
    "automatic-local",
    "automatic-with-approved-external",
})
DEFAULT_RAG_MODE = "manual"

RAG_RUN_STATES = frozenset({
    "created",
    "validating",
    "retrieving",
    "filtering",
    "packing",
    "awaiting-external-approval",
    "generating",
    "validating-answer",
    "completed",
    "completed-with-warnings",
    "cancelling",
    "cancelled",
    "failed",
    "interrupted",
})
TERMINAL_RAG_STATES = frozenset({"completed", "completed-with-warnings", "cancelled", "failed", "interrupted"})

CONTEXT_BLOCK_TYPES = frozenset({
    "system-policy",
    "task-constraint",
    "session-memory",
    "long-term-memory",
    "project-memory",
    "retrieved-evidence",
    "recent-message",
    "current-user-request",
    "tool-result",
    "output-contract",
})

TRUST_LEVELS = frozenset({
    "trusted-system",
    "trusted-user-approved",
    "trusted-local-execution",
    "untrusted-retrieved",
    "untrusted-external",
})

CLAIM_TYPES = frozenset({
    "factual",
    "summary",
    "recommendation",
    "calculation",
    "interpretation",
    "procedural",
    "opinion",
})

SUPPORT_STATES = frozenset({
    "supported",
    "partially-supported",
    "unsupported",
    "contradicted",
    "not-applicable",
})

INJECTION_STATES = frozenset({"none", "possible", "likely", "blocked"})
FRESHNESS_STATES = frozenset({"current", "possibly-stale", "stale", "unknown"})

MAX_SELECTED_COLLECTIONS = 20
MAX_SELECTED_SOURCES = 100
DEFAULT_RETRIEVED_CHUNKS = 20
MAX_RETRIEVED_CHUNKS = 100
DEFAULT_EVIDENCE_BLOCKS = 8
MAX_EVIDENCE_BLOCKS = 30
DEFAULT_DISTINCT_SOURCES = 3
MAX_DISTINCT_SOURCES = 20
MAX_EVIDENCE_TEXT_CHARS = 2_000
DEFAULT_EVIDENCE_BUDGET_RATIO = 0.50
HARD_MAX_EVIDENCE_BUDGET_RATIO = 0.60


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def estimate_tokens(text: str) -> int:
    clean = (text or "").strip()
    if not clean:
        return 0
    return max(1, (len(clean) + 3) // 4)
