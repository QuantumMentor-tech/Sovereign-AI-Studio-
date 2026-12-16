"""
Data models and contracts for Step 68: Sovereign Research Agent.
"""
from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ResearchType(str, Enum):
    GENERAL = "general"
    TECHNICAL = "technical"
    SCIENTIFIC_SUPPORT = "scientific-support"
    MARKET = "market"
    INDUSTRY = "industry"
    PRODUCT = "product"
    COMPETITOR = "competitor"
    POLICY = "policy"
    REGULATORY_SUPPORT = "regulatory-support"
    HISTORICAL = "historical"
    TREND = "trend"
    COMPARATIVE = "comparative"
    LITERATURE_REVIEW_SUPPORT = "literature-review-support"
    FACT_CHECK = "fact-check"
    SOURCE_AUDIT = "source-audit"


class ResearchRiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    RESTRICTED = "restricted"


class ResearchProjectStatus(str, Enum):
    DRAFT = "draft"
    PLANNING = "planning"
    AWAITING_PLAN_APPROVAL = "awaiting-plan-approval"
    RESEARCHING = "researching"
    SOURCE_REVIEW = "source-review"
    EVIDENCE_REVIEW = "evidence-review"
    SYNTHESIS = "synthesis"
    REPORT_REVIEW = "report-review"
    COMPLETED = "completed"
    COMPLETED_WITH_WARNINGS = "completed-with-warnings"
    CANCELLED = "cancelled"
    FAILED = "failed"
    ARCHIVED = "archived"


class FreshnessRequirement(str, Enum):
    HISTORICAL = "historical"
    STABLE = "stable"
    RECENT = "recent"
    CURRENT = "current"
    REAL_TIME_NOT_SUPPORTED = "real-time-not-supported"


class SourceCategory(str, Enum):
    OFFICIAL_PRIMARY = "official-primary"
    PEER_REVIEWED = "peer-reviewed"
    STANDARDS_BODY = "standards-body"
    GOVERNMENT = "government"
    COURT_OR_REGULATOR = "court-or-regulator"
    COMPANY_PRIMARY = "company-primary"
    TECHNICAL_DOCUMENTATION = "technical-documentation"
    REPUTABLE_NEWS = "reputable-news"
    INDUSTRY_ANALYSIS = "industry-analysis"
    ACADEMIC_SECONDARY = "academic-secondary"
    PROFESSIONAL_SECONDARY = "professional-secondary"
    COMMUNITY_SOURCE = "community-source"
    SOCIAL_SOURCE = "social-source"
    USER_PROVIDED = "user-provided"
    UNKNOWN = "unknown"


class SourceState(str, Enum):
    DISCOVERED = "discovered"
    RETRIEVING = "retrieving"
    RETRIEVED = "retrieved"
    VALIDATED = "validated"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    STALE = "stale"
    UNAVAILABLE = "unavailable"
    BLOCKED = "blocked"
    FAILED = "failed"
    REMOVED = "removed"


class ClaimSupportState(str, Enum):
    SUPPORTED = "supported"
    PARTIALLY_SUPPORTED = "partially-supported"
    UNSUPPORTED = "unsupported"
    CONTRADICTED = "contradicted"
    UNCERTAIN = "uncertain"
    NOT_APPLICABLE = "not-applicable"


class ResearchAgentSettings(BaseModel):
    settings_id: str = "default"
    enabled: bool = False
    allow_browser_research: bool = False
    prefer_local_models: bool = True
    allow_external_with_approval: bool = False
    max_sources: int = 50
    max_pages_per_domain: int = 10
    max_public_domains: int = 20
    updated_at: str = ""


class ResearchAgentSettingsUpdate(BaseModel):
    enabled: bool | None = None
    allow_browser_research: bool | None = None
    prefer_local_models: bool | None = None
    allow_external_with_approval: bool | None = None
    max_sources: int | None = Field(default=None, ge=1, le=100)
    max_pages_per_domain: int | None = Field(default=None, ge=1, le=25)
    max_public_domains: int | None = Field(default=None, ge=1, le=50)


class CreateResearchProjectRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    workspace_id: str = Field(..., min_length=1, max_length=128)
    title: str = Field(..., min_length=2, max_length=300)
    description: str = ""
    research_type: ResearchType = ResearchType.GENERAL
    question: str = Field(..., min_length=3, max_length=2000)
    freshness_requirement: FreshnessRequirement = FreshnessRequirement.STABLE
    citation_style: str = "inline-source-labels"


class UpdateResearchProjectRequest(BaseModel):
    title: str | None = None
    status: ResearchProjectStatus | None = None


class ResearchProjectRecord(BaseModel):
    research_project_id: str
    project_id: str
    workspace_id: str
    title: str
    description: str
    research_type: ResearchType
    risk_level: ResearchRiskLevel
    status: ResearchProjectStatus
    research_question_id: str | None = None
    citation_style: str = "inline-source-labels"
    revision: int = 1
    created_at: str = ""
    updated_at: str = ""


class CreateResearchPlanRequest(BaseModel):
    local_first: bool = True
    steps: list[str] = Field(default_factory=list)


class DiscoverSourcesRequest(BaseModel):
    local_collection_ids: list[str] = Field(default_factory=list)
    public_urls: list[str] = Field(default_factory=list)
    query: str = ""


class SourceDecisionRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=500)


class SynthesizeResearchRequest(BaseModel):
    title: str | None = None
    claims: list[str] = Field(default_factory=list)
    contradictions: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)


class ExportReportRequest(BaseModel):
    export_format: str = "Markdown"
    filename: str = Field(..., min_length=1, max_length=200)
