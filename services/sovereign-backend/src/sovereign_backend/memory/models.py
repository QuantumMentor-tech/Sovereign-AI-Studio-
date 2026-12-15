"""
Domain models, vocabularies, and limits for Step 58: Conversation and Session Memory.
"""
from __future__ import annotations

from datetime import datetime, timezone

SESSION_MEMORY_POLICY_VERSION = "1.0.0"
DEFAULT_MEMORY_MODE = "history-only"

MEMORY_MODES: frozenset[str] = frozenset({
    "disabled",
    "history-only",
    "summary-enabled",
    "structured-session-memory",
})

ALLOWED_MEMORY_TYPES: frozenset[str] = frozenset({
    "session-fact",
    "decision",
    "constraint",
    "preference-for-current-session",
    "unresolved-question",
    "action-item",
    "goal",
    "definition",
    "artifact-reference",
    "source-reference",
    "execution-outcome",
    "error-and-resolution",
    "temporary-instruction",
})

FORBIDDEN_MEMORY_TYPES: frozenset[str] = frozenset({
    "medical-profile",
    "legal-profile",
    "financial-profile",
    "political-profile",
    "religious-profile",
    "biometric-profile",
    "credential",
    "password",
    "secret",
    "private-key",
    "provider-reasoning",
    "hidden-chain-of-thought",
})

MEMORY_STATES: frozenset[str] = frozenset({
    "candidate",
    "approved",
    "rejected",
    "superseded",
    "expired",
    "deleted",
    "invalid",
})

VERIFICATION_STATES: frozenset[str] = frozenset({
    "user-stated",
    "assistant-inferred",
    "execution-verified",
    "user-verified",
    "contradicted",
    "unknown",
})

CONFIDENCE_LEVELS: frozenset[str] = frozenset({
    "high",
    "medium",
    "low",
    "unknown",
})

COMPACTION_POLICIES: frozenset[str] = frozenset({
    "manual",
    "automatic-local",
    "disabled",
})

CONFLICT_RESOLUTION_STATES: frozenset[str] = frozenset({
    "unresolved",
    "keep-newer",
    "keep-older",
    "keep-both-with-context",
    "user-resolved",
    "invalidated",
})

MAX_SUMMARY_TEXT_CHARS = 8000
MAX_SUMMARY_DECISIONS = 50
MAX_SUMMARY_CONSTRAINTS = 50
MAX_SUMMARY_QUESTIONS = 50
MAX_SUMMARY_ACTION_ITEMS = 100
MAX_SUMMARY_SOURCE_MESSAGES = 500
MAX_MEMORY_BUDGET_RATIO = 0.20


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
