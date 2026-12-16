"""
Domain models, vocabularies, and constants for Step 60: Project and Workspace Memory.
"""
from __future__ import annotations

from datetime import datetime, timezone

PROJECT_MEMORY_POLICY_VERSION = "1.0.0"

DEFAULT_PROJECT_BUDGET_RATIO = 0.20
HARD_MAX_COMBINED_BUDGET_RATIO = 0.30
MIN_PRIORITY = 1
MAX_PRIORITY = 5
DEFAULT_PRIORITY = 3

SCOPE_TYPES = frozenset({"project", "workspace", "repository"})

PROJECT_CATEGORIES = frozenset({
    "project-goal",
    "project-description",
    "architecture-decision",
    "technology-choice",
    "coding-convention",
    "directory-role",
    "file-role",
    "approved-command",
    "build-instruction",
    "test-instruction",
    "ui-ux-rule",
    "security-rule",
    "privacy-rule",
    "deployment-rule",
    "do-not-change-rule",
    "known-limitation",
    "open-question",
    "milestone",
    "artifact-reference",
    "repository-reference",
    "dependency-decision",
    "error-and-resolution",
    "terminology",
    "workflow-rule",
    "agent-instruction",
})

SOURCE_TYPES = frozenset({
    "manual",
    "session-promotion",
    "execution-result",
    "workspace-operation",
    "git-operation",
    "artifact-reference",
    "project-record",
    "approved-import",
    "future-document-ingestion",
})

UNAVAILABLE_SOURCE_TYPES = frozenset({"future-document-ingestion"})

ADR_STATUSES = frozenset({"proposed", "accepted", "deprecated", "superseded", "rejected"})

STALENESS_STATES = frozenset({"current", "possibly-stale", "stale", "invalid-reference", "unknown"})

ITEM_STATUSES = frozenset({
    "candidate",
    "active",
    "inactive",
    "superseded",
    "contradicted",
    "stale",
    "expired",
    "deleted",
    "invalid",
})

CONTEXT_ELIGIBILITY_MODES = frozenset({"automatic", "task-matched", "manual-only", "never"})

CONFLICT_TYPES = frozenset({
    "scope-conflict",
    "decision-conflict",
    "technology-conflict",
    "command-conflict",
    "path-conflict",
    "ui-rule-conflict",
    "security-conflict",
    "revision-conflict",
    "project-user-preference-conflict",
})

CONFLICT_RESOLUTION_STATES = frozenset({
    "open",
    "resolved-keep-a",
    "resolved-keep-b",
    "resolved-keep-both",
    "project-specific-override",
    "core-policy-wins",
    "dismissed",
})


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def estimate_tokens(text: str) -> int:
    clean = (text or "").strip()
    if not clean:
        return 0
    return max(1, (len(clean) + 3) // 4)
