"""
Domain models and constants for Step 59: User Profile and Long-Term Memory.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any
from pydantic import BaseModel, Field

LONG_TERM_MEMORY_POLICY_VERSION = "1.0.0"

DEFAULT_BUDGET_RATIO = 0.15
HARD_MAX_BUDGET_RATIO = 0.25
MIN_PRIORITY = 1
MAX_PRIORITY = 5
DEFAULT_PRIORITY = 3

ALLOWED_CATEGORIES = frozenset({
    "user-preference",
    "communication-preference",
    "workflow-preference",
    "stable-goal",
    "reusable-constraint",
    "tool-preference",
    "model-preference",
    "provider-preference",
    "accessibility-preference",
    "output-format-preference",
    "personal-note",
})

PROHIBITED_CATEGORIES = frozenset({
    "password",
    "api-key",
    "private-key",
    "authentication-token",
    "recovery-code",
    "hidden-chain-of-thought",
    "provider-reasoning",
    "medical-profile",
    "legal-profile",
    "financial-profile",
    "political-profile",
    "religious-profile",
    "biometric-profile",
    "criminal-profile",
})

SCOPES = frozenset({"global", "domain", "agent", "tool-category"})
SOURCE_TYPES = frozenset({"manual", "session-promotion", "user-confirmed-suggestion", "import"})
CONFIDENCE_LEVELS = frozenset({"low", "medium", "high"})
VERIFICATION_STATES = frozenset({"user-approved", "user-edited", "user-confirmed", "imported"})
SENSITIVITY_CATEGORIES = frozenset({"public", "internal", "personal", "confidential", "restricted"})
CONTEXT_ELIGIBILITY_MODES = frozenset({"automatic", "manual-only", "never"})
EXPIRATION_POLICIES = frozenset({"never", "30-days", "90-days", "180-days", "1-year", "custom"})
ITEM_STATUSES = frozenset({"active", "archived", "deleted", "expired", "superseded"})
CONFLICT_RESOLUTION_STATES = frozenset({"open", "resolved-keep-a", "resolved-keep-b", "resolved-keep-both", "dismissed"})
PROMOTION_STATUSES = frozenset({"pending", "approved", "rejected"})

EXPIRATION_DAYS_MAP: dict[str, int] = {
    "30-days": 30,
    "90-days": 90,
    "180-days": 180,
    "1-year": 365,
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def compute_expires_at(
    expiration_policy: str,
    custom_expires_at: str | None = None,
    *,
    now: datetime | None = None,
) -> str | None:
    policy = (expiration_policy or "never").strip().lower()
    if policy not in EXPIRATION_POLICIES:
        raise ValueError(f"Unsupported expiration_policy '{policy}'.")
    if policy == "never":
        return None
    if policy == "custom":
        if not custom_expires_at:
            raise ValueError("custom_expires_at is required when expiration_policy is 'custom'.")
        parsed = datetime.fromisoformat(custom_expires_at.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.isoformat()
    base = now or datetime.now(timezone.utc)
    days = EXPIRATION_DAYS_MAP[policy]
    return (base + timedelta(days=days)).isoformat()


def estimate_tokens(text: str) -> int:
    clean = (text or "").strip()
    if not clean:
        return 0
    return max(1, (len(clean) + 3) // 4)


class LongTermMemorySettingsModel(BaseModel):
    user_profile_id: str
    enabled: bool = True
    automatic_context_use: bool = False
    suggestion_enabled: bool = True
    default_budget_ratio: float = DEFAULT_BUDGET_RATIO
    max_budget_ratio: float = HARD_MAX_BUDGET_RATIO
    default_expiration: str = "never"
    revision: int = 1
    updated_at: str


class LongTermMemoryItemModel(BaseModel):
    long_term_memory_id: str
    user_profile_id: str
    category: str
    scope: str = "global"
    scope_target: str | None = None
    title: str
    statement: str
    structured_value: dict[str, Any] = Field(default_factory=dict)
    source_type: str
    confidence: str = "medium"
    verification_state: str = "user-approved"
    sensitivity_category: str = "internal"
    context_eligibility: str = "automatic"
    priority: int = DEFAULT_PRIORITY
    status: str = "active"
    revision: int = 1
    expiration_policy: str = "never"
    created_at: str
    updated_at: str
    last_used_at: str | None = None
    expires_at: str | None = None


class LongTermMemoryRevisionModel(BaseModel):
    revision_id: str
    long_term_memory_id: str
    revision: int
    title: str
    statement: str
    structured_value: dict[str, Any] = Field(default_factory=dict)
    scope: str = "global"
    scope_target: str | None = None
    confidence: str
    verification_state: str
    sensitivity_category: str
    context_eligibility: str
    priority: int
    status: str
    expiration_policy: str
    expires_at: str | None = None
    change_reason: str = ""
    created_at: str


class LongTermMemoryPromotionModel(BaseModel):
    promotion_id: str
    user_profile_id: str
    source_session_id: str
    source_session_item_id: str
    long_term_memory_id: str | None = None
    status: str = "pending"
    proposed_category: str
    proposed_scope: str = "global"
    proposed_scope_target: str | None = None
    proposed_title: str
    proposed_statement: str
    sensitivity_category: str
    rejection_reason: str | None = None
    created_at: str
    decided_at: str | None = None


class LongTermMemoryConflictModel(BaseModel):
    conflict_id: str
    user_profile_id: str
    memory_item_a_id: str
    memory_item_b_id: str
    conflict_type: str
    reason: str
    resolution_state: str = "open"
    winning_memory_id: str | None = None
    resolution_note: str | None = None
    created_at: str
    resolved_at: str | None = None


class LongTermMemoryUseRecordModel(BaseModel):
    use_record_id: str
    user_profile_id: str
    session_id: str
    execution_id: str | None = None
    long_term_memory_id: str
    memory_revision: int
    selection_reason: str
    estimated_tokens: int
    included: bool = True
    excluded_reason: str | None = None
    created_at: str
