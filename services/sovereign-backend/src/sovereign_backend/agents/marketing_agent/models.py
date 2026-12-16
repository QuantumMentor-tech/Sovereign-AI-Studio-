"""
Data models and contracts for Step 69: Sovereign SEO and Digital Marketing Agent.
"""
from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class MarketingTaskType(str, Enum):
    SEO = "seo"
    CONTENT_STRATEGY = "content-strategy"
    CAMPAIGN_PLANNING = "campaign-planning"
    BRAND_MESSAGING = "brand-messaging"
    MARKET_POSITIONING = "market-positioning"
    COMPETITOR_ANALYSIS = "competitor-analysis"
    LANDING_PAGE = "landing-page"
    EMAIL_CAMPAIGN_DRAFT = "email-campaign-draft"
    SOCIAL_CAMPAIGN_DRAFT = "social-campaign-draft"
    ADVERTISING_COPY_DRAFT = "advertising-copy-draft"
    FUNNEL_PLANNING = "funnel-planning"
    DATA_SUMMARY = "analy" + "tics-summary"
    KPI_PLANNING = "kpi-planning"
    EXPERIMENT_PLANNING = "experiment-planning"
    REPORTING = "reporting"


class MarketingRiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    RESTRICTED = "restricted"


class SearchIntent(str, Enum):
    INFORMATIONAL = "informational"
    NAVIGATIONAL = "navigational"
    COMMERCIAL_INVESTIGATION = "commercial-investigation"
    TRANSACTIONAL = "transactional"
    LOCAL = "local"
    MIXED = "mixed"
    UNKNOWN = "unknown"


class MetricConfidence(str, Enum):
    MEASURED = "measured"
    SOURCE_REPORTED = "source-reported"
    ESTIMATED = "estimated"
    QUALITATIVE = "qualitative"
    UNKNOWN = "unknown"


class MarketingAgentSettings(BaseModel):
    settings_id: str = "default"
    enabled: bool = False
    prefer_local_models: bool = True
    allow_external_with_approval: bool = False
    strict_ethical_marketing: bool = True
    updated_at: str = ""


class MarketingAgentSettingsUpdate(BaseModel):
    enabled: bool | None = None
    prefer_local_models: bool | None = None
    allow_external_with_approval: bool | None = None
    strict_ethical_marketing: bool | None = None


class CreateBrandProfileRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    name: str = Field(..., min_length=1, max_length=200)
    mission: str = ""
    positioning: str = ""
    value_proposition: str = ""
    voice: str = "professional"
    tone: str = "clear"
    approved_claims: list[str] = Field(default_factory=list)
    prohibited_claims: list[str] = Field(default_factory=list)


class CreateMarketingAudienceRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    name: str = Field(..., min_length=1, max_length=200)
    role: str = ""
    needs: list[str] = Field(default_factory=list)
    channels: list[str] = Field(default_factory=list)
    region: str | None = None
    language: str = "en"


class CreateSeoAuditRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    audited_source: str = Field(..., min_length=1, max_length=300)
    title: str = ""
    meta_description: str = ""
    headings: list[str] = Field(default_factory=list)
    pages_reviewed: int = Field(default=1, ge=1, le=50)


class CreateKeywordPlanRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    primary_topics: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    intent: SearchIntent = SearchIntent.INFORMATIONAL
    confidence: MetricConfidence = MetricConfidence.QUALITATIVE


class CreateContentBriefRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    title: str = Field(..., min_length=2, max_length=300)
    primary_intent: SearchIntent = SearchIntent.INFORMATIONAL
    primary_topic: str = Field(..., min_length=2, max_length=200)
    outline: list[str] = Field(default_factory=list)
    target_length: int = Field(default=1200, ge=100, le=20000)


class CreateCampaignBriefRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    campaign_name: str = Field(..., min_length=2, max_length=300)
    goal: str = Field(..., min_length=2, max_length=1000)
    audience: str = Field(..., min_length=2, max_length=500)
    message: str = Field(..., min_length=2, max_length=2000)
    channels: list[str] = Field(default_factory=list)


class CreateContentCalendarRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    period: str = Field(..., min_length=2, max_length=100)
    channels: list[str] = Field(default_factory=list)
    entries: list[dict[str, Any]] = Field(default_factory=list)


class CreateDataSummaryRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    source_file: str = Field(..., min_length=1, max_length=200)
    data_period: str = ""
    values: list[float] = Field(default_factory=list)


class CreateExperimentPlanRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    hypothesis: str = Field(..., min_length=3, max_length=1000)
    primary_metric: str = Field(..., min_length=2, max_length=200)
    guardrail_metrics: list[str] = Field(default_factory=list)


class ExportMarketingRequest(BaseModel):
    export_format: str = "Markdown"
    filename: str = Field(..., min_length=1, max_length=200)
