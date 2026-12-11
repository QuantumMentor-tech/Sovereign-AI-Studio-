"""
Domain models and vocabularies for Phase 8 Step 46:
Agent Registry and Skill Manifest System.
Declarative definitions only — no agent or skill execution exists.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

AgentCategory = Literal["general", "development", "writing", "business", "research", "marketing"]
AgentStatus = Literal["enabled", "disabled", "unavailable", "invalid", "deprecated"]
SkillStatus = Literal["available", "unavailable", "future", "invalid", "deprecated"]
AgentRiskLevel = Literal["low", "moderate", "high", "critical"]
HumanReviewPolicy = Literal[
    "always",
    "before-external-action",
    "before-persistent-change",
    "before-publication",
    "before-send",
    "risk-based",
]
AssignmentType = Literal["required", "optional", "recommended"]
CompatibilityResult = Literal["compatible", "compatible-with-warning", "incompatible", "unknown"]

APPROVED_AGENT_CATEGORIES: frozenset[str] = frozenset(
    {"general", "development", "writing", "business", "research", "marketing"}
)
APPROVED_PERMISSIONS: frozenset[str] = frozenset(
    {
        "project-read",
        "project-write",
        "workspace-read",
        "workspace-write",
        "registry-read",
        "session-read",
        "session-write",
        "provider-use",
        "local-model-use",
        "future-file-read",
        "future-file-write",
        "future-network-research",
        "future-tool-invoke",
        "future-agent-delegate",
    }
)
APPROVED_RISK_LEVELS: frozenset[str] = frozenset({"low", "moderate", "high", "critical"})
APPROVED_REVIEW_POLICIES: frozenset[str] = frozenset(
    {
        "always",
        "before-external-action",
        "before-persistent-change",
        "before-publication",
        "before-send",
        "risk-based",
    }
)
MAX_MANIFEST_BYTES = 256 * 1024  # 256 KiB


@dataclass(slots=True)
class AgentDefinitionRecord:
    agent_id: str
    display_name: str
    description: str
    agent_category: AgentCategory
    current_version: str
    status: AgentStatus
    risk_level: AgentRiskLevel
    human_review_policy: HumanReviewPolicy
    created_by: str
    created_at: str
    updated_at: str
    enabled: bool = False
    enable_revision: int = 1
    manifest: dict[str, object] = field(default_factory=dict)
    manifest_checksum: str = ""


@dataclass(slots=True)
class AgentVersionRecord:
    agent_version_id: str
    agent_id: str
    version: str
    manifest_json: str
    manifest_checksum: str
    status: str
    created_at: str
    superseded_at: str | None = None


@dataclass(slots=True)
class SkillDefinitionRecord:
    skill_id: str
    display_name: str
    description: str
    skill_category: str
    current_version: str
    status: SkillStatus
    risk_level: AgentRiskLevel
    created_by: str
    created_at: str
    updated_at: str
    manifest: dict[str, object] = field(default_factory=dict)
    manifest_checksum: str = ""


@dataclass(slots=True)
class SkillVersionRecord:
    skill_version_id: str
    skill_id: str
    version: str
    manifest_json: str
    manifest_checksum: str
    status: str
    created_at: str
    superseded_at: str | None = None


@dataclass(slots=True)
class AgentSkillAssignmentRecord:
    assignment_id: str
    agent_id: str
    agent_version: str
    skill_id: str
    skill_version: str
    assignment_type: AssignmentType
    enabled: bool
    configuration: dict[str, object]
    revision: int
    created_at: str
    updated_at: str


@dataclass(slots=True)
class CompatibilityEvaluationRecord:
    entity_kind: Literal["agent", "skill", "assignment"]
    entity_id: str
    result: CompatibilityResult
    reasons: list[str]
    warnings: list[str]
