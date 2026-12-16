"""
Data models and contracts for Step 66: Sovereign Writing and Publishing Agent.
"""
from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class WritingContentType(str, Enum):
    ARTICLE = "article"
    BLOG_POST = "blog-post"
    REPORT = "report"
    GUIDE = "guide"
    TUTORIAL = "tutorial"
    DOCUMENTATION = "documentation"
    PRODUCT_DESCRIPTION = "product-description"
    LANDING_PAGE_COPY = "landing-page-copy"
    NEWSLETTER_DRAFT = "newsletter-draft"
    EMAIL_COPY_DRAFT = "email-copy-draft"
    SCRIPT = "script"
    SPEECH = "speech"
    BOOK_CHAPTER = "book-chapter"
    WHITE_PAPER = "white-paper"
    CASE_STUDY = "case-study"
    PRESS_RELEASE_DRAFT = "press-release-draft"
    SOCIAL_POST_DRAFT = "social-post-draft"
    TECHNICAL_SPECIFICATION = "technical-specification"
    EXECUTIVE_SUMMARY = "executive-summary"
    PROPOSAL_DRAFT = "proposal-draft"


class WritingMode(str, Enum):
    BRAINSTORM = "brainstorm"
    OUTLINE = "outline"
    DRAFT = "draft"
    EXPAND = "expand"
    SHORTEN = "shorten"
    REWRITE = "rewrite"
    EDIT = "edit"
    PROOFREAD = "proofread"
    FACT_CHECK = "fact-check"
    CITATION_REVIEW = "citation-review"
    STYLE_REVIEW = "style-review"
    READABILITY_REVIEW = "readability-review"
    PUBLICATION_READINESS = "publication-readiness"
    EXPORT = "export"


class WritingPurpose(str, Enum):
    INFORM = "inform"
    EXPLAIN = "explain"
    TEACH = "teach"
    PERSUADE = "persuade"
    SUMMARIZE = "summarize"
    DOCUMENT = "document"
    MARKET = "market"
    ANNOUNCE = "announce"
    ENTERTAIN = "entertain"
    PREPARE_FOR_REVIEW = "prepare-for-review"


class WritingTone(str, Enum):
    FORMAL = "formal"
    PROFESSIONAL = "professional"
    CONVERSATIONAL = "conversational"
    TECHNICAL = "technical"
    ACADEMIC = "academic"
    FRIENDLY = "friendly"
    DIRECT = "direct"
    PERSUASIVE = "persuasive"
    NEUTRAL = "neutral"
    AUTHORITATIVE_BUT_CAUTIOUS = "authoritative-but-cautious"


class WritingProjectStatus(str, Enum):
    IDEA = "idea"
    PLANNING = "planning"
    OUTLINE_REVIEW = "outline-review"
    DRAFTING = "drafting"
    EDITORIAL_REVIEW = "editorial-review"
    FACT_CHECK = "fact-check"
    READY_FOR_USER_REVIEW = "ready-for-user-review"
    PUBLICATION_READY_DRAFT = "publication-ready-draft"
    ARCHIVED = "archived"


class OriginalityState(str, Enum):
    LOW_OVERLAP = "low-overlap"
    MODERATE_OVERLAP = "moderate-overlap"
    HIGH_OVERLAP = "high-overlap"
    UNKNOWN = "unknown"


class ReadinessStatus(str, Enum):
    READY = "ready"
    READY_WITH_WARNINGS = "ready-with-warnings"
    NOT_READY = "not-ready"


class ExportFormat(str, Enum):
    MARKDOWN = "Markdown"
    PLAIN_TEXT = "plain text"
    DOCX = "DOCX"
    HTML_SAFE = "HTML-safe"
    JSON_PACKAGE = "JSON package"


class WritingAgentSettings(BaseModel):
    settings_id: str = "default"
    enabled: bool = False
    prefer_local_models: bool = True
    allow_external_with_approval: bool = False
    require_outline_for_long_form: bool = True
    max_quote_words: int = 60
    updated_at: str = ""


class WritingAgentSettingsUpdate(BaseModel):
    enabled: bool | None = None
    prefer_local_models: bool | None = None
    allow_external_with_approval: bool | None = None
    require_outline_for_long_form: bool | None = None
    max_quote_words: int | None = Field(default=None, ge=10, le=120)


class CreateWritingProjectRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    workspace_id: str = Field(..., min_length=1, max_length=128)
    title: str = Field(..., min_length=2, max_length=300)
    content_type: WritingContentType
    purpose: WritingPurpose
    audience_profile_id: str | None = None
    style_guide_id: str | None = None
    language: str = "en"
    target_length: int = Field(default=1000, ge=50, le=50000)


class UpdateWritingProjectRequest(BaseModel):
    title: str | None = None
    status: WritingProjectStatus | None = None
    target_length: int | None = Field(default=None, ge=50, le=50000)


class WritingProjectRecord(BaseModel):
    writing_project_id: str
    project_id: str
    workspace_id: str
    title: str
    content_type: WritingContentType
    purpose: WritingPurpose
    audience_profile_id: str | None = None
    style_guide_id: str | None = None
    language: str = "en"
    status: WritingProjectStatus = WritingProjectStatus.IDEA
    target_length: int = 1000
    source_policy: str = "explicit_only"
    citation_policy: str = "inline-source-labels"
    revision: int = 1
    created_at: str = ""
    updated_at: str = ""


class OutlineSection(BaseModel):
    heading: str
    purpose: str
    key_points: list[str] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)
    estimated_length: int = 250
    status: str = "draft"


class CreateOutlineRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=300)
    thesis_or_objective: str = Field(..., min_length=3, max_length=2000)
    sections: list[OutlineSection] = Field(default_factory=list)
    source_needs: list[str] = Field(default_factory=list)
    word_budget: int = Field(default=1000, ge=50, le=50000)


class OutlineRecord(BaseModel):
    outline_id: str
    writing_project_id: str
    current_revision: int
    status: str
    title: str
    thesis_or_objective: str
    sections: list[OutlineSection] = Field(default_factory=list)
    word_budget: int = 1000
    approved_at: str | None = None
    created_at: str = ""
    updated_at: str = ""


class SourceBindingInput(BaseModel):
    source_id: str
    source_revision: str = "rev-1"
    source_type: str = "knowledge_collection"
    active: bool = True
    confidential: bool = False
    excerpt_text: str | None = None


class CreateDraftRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=100000)
    short_form: bool = False
    sources: list[SourceBindingInput] = Field(default_factory=list)
    change_summary: str = "Initial draft"
    tone: WritingTone = WritingTone.PROFESSIONAL


class ReviseDraftRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=100000)
    change_summary: str = Field(..., min_length=1, max_length=500)


class DraftRecord(BaseModel):
    draft_id: str
    writing_project_id: str
    outline_id: str | None = None
    current_revision: int
    status: str
    content: str
    content_digest: str
    change_summary: str
    editorial_state: str
    citation_state: str
    originality_state: OriginalityState
    created_at: str = ""
    updated_at: str = ""


class ExportDraftRequest(BaseModel):
    export_format: ExportFormat = ExportFormat.MARKDOWN
    filename: str = Field(..., min_length=1, max_length=200)
    include_citations: bool = True
    include_sources: bool = True
    include_editorial_report: bool = True
