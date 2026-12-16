"""
Data models and contracts for Step 67: Sovereign Business and Email Agent.
"""
from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class BusinessTaskType(str, Enum):
    COMMUNICATION = "communication"
    MEETING = "meeting"
    PLANNING = "planning"
    REPORTING = "reporting"
    PROPOSAL = "proposal"
    POLICY = "policy"
    PROCEDURE = "procedure"
    DECISION_SUPPORT = "decision-support"
    CUSTOMER_SUPPORT = "customer-support"
    SALES_DRAFT = "sales-draft"
    PAYMENT_REMINDER = "payment-reminder"
    DATA_SUMMARY = "data-summary"
    RISK_REVIEW = "risk-review"


class CommunicationRiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    RESTRICTED = "restricted"


class ConfidentialityLevel(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    UNKNOWN = "unknown"


class EmailDraftType(str, Enum):
    NEW = "new"
    REPLY = "reply"
    REPLY_ALL = "reply-all"
    FORWARD = "forward"
    FOLLOW_UP = "follow-up"
    REMINDER = "reminder"
    CUSTOMER_SUPPORT = "customer-support"
    SALES_OUTREACH = "sales-outreach"
    INTERNAL_ANNOUNCEMENT = "internal-announcement"
    PAYMENT_REMINDER = "payment-reminder"


class EmailDraftStatus(str, Enum):
    DRAFT = "draft"
    REVIEW_REQUIRED = "review-required"
    READY_FOR_USER = "ready-for-user"
    EXPORTED = "exported"
    ARCHIVED = "archived"


class ActionItemStatus(str, Enum):
    PROPOSED = "proposed"
    CONFIRMED = "confirmed"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    BLOCKED = "blocked"


class BusinessDocumentType(str, Enum):
    PROJECT_BRIEF = "project-brief"
    BUSINESS_PROPOSAL = "business-proposal"
    STATEMENT_OF_WORK_DRAFT = "statement-of-work-draft"
    EXECUTIVE_SUMMARY = "executive-summary"
    STATUS_REPORT = "status-report"
    DECISION_MEMO = "decision-memo"
    RISK_REGISTER = "risk-register"
    POLICY_DRAFT = "policy-draft"
    STANDARD_OPERATING_PROCEDURE = "standard-operating-procedure"
    CUSTOMER_SUPPORT_TEMPLATE = "customer-support-template"
    SALES_OUTREACH_TEMPLATE = "sales-outreach-template"
    PAYMENT_REMINDER_TEMPLATE = "payment-reminder-template"
    INTERNAL_ANNOUNCEMENT_DRAFT = "internal-announcement-draft"


class BusinessAgentSettings(BaseModel):
    settings_id: str = "default"
    enabled: bool = False
    prefer_local_models: bool = True
    allow_external_with_approval: bool = False
    require_recipient_review: bool = True
    block_restricted_external: bool = True
    updated_at: str = ""


class BusinessAgentSettingsUpdate(BaseModel):
    enabled: bool | None = None
    prefer_local_models: bool | None = None
    allow_external_with_approval: bool | None = None
    require_recipient_review: bool | None = None
    block_restricted_external: bool | None = None


class RecipientRecord(BaseModel):
    recipient_id: str = ""
    display_name: str = ""
    email_address: str = Field(..., min_length=3, max_length=254)
    organization: str = ""
    role: str = ""
    relationship: str = ""
    internal_or_external: str = "external"
    confidentiality_clearance: ConfidentialityLevel = ConfidentialityLevel.INTERNAL
    source: str = "user_supplied"
    verification_state: str = "unconfirmed"
    created_at: str = ""


class CreateEmailDraftRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    source_message_id: str | None = None
    thread_references: list[str] = Field(default_factory=list)
    draft_type: EmailDraftType = EmailDraftType.NEW
    to: list[RecipientRecord] = Field(default_factory=list)
    cc: list[RecipientRecord] = Field(default_factory=list)
    bcc: list[RecipientRecord] = Field(default_factory=list)
    subject: str = Field(..., max_length=500)
    plain_text_body: str = Field(..., min_length=1, max_length=50000)
    attachment_references: list[str] = Field(default_factory=list)
    confidentiality: ConfidentialityLevel = ConfidentialityLevel.INTERNAL


class UpdateEmailDraftRequest(BaseModel):
    subject: str | None = None
    plain_text_body: str | None = None
    status: EmailDraftStatus | None = None


class BusinessEmailDraftRecord(BaseModel):
    business_email_draft_id: str
    project_id: str
    source_message_id: str | None = None
    thread_references: list[str] = Field(default_factory=list)
    draft_type: EmailDraftType
    to: list[RecipientRecord] = Field(default_factory=list)
    cc: list[RecipientRecord] = Field(default_factory=list)
    bcc: list[RecipientRecord] = Field(default_factory=list)
    subject: str
    plain_text_body: str
    safe_html_body: str = ""
    attachment_references: list[str] = Field(default_factory=list)
    confidentiality: ConfidentialityLevel
    risk_level: CommunicationRiskLevel
    recipient_review_state: str = "pending"
    content_review_state: str = "pending"
    status: EmailDraftStatus = EmailDraftStatus.DRAFT
    revision: int = 1
    created_at: str = ""
    updated_at: str = ""


class CreateMeetingAgendaRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    title: str = Field(..., min_length=2, max_length=300)
    objective: str = Field(..., min_length=2, max_length=2000)
    participants: list[str] = Field(default_factory=list)
    date_reference: str | None = None
    duration: str | None = None
    topics: list[str] = Field(default_factory=list)


class CreateMeetingNotesRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    title: str = Field(..., min_length=2, max_length=300)
    participants: list[str] = Field(default_factory=list)
    summary: str = Field(..., min_length=2, max_length=10000)
    decisions: list[str] = Field(default_factory=list)
    action_items: list[str] = Field(default_factory=list)


class CreateActionItemRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    source_type: str = "manual"
    source_id: str = "manual"
    title: str = Field(..., min_length=2, max_length=300)
    description: str = ""
    owner: str | None = None
    due_date: str | None = None
    priority: str = "medium"


class UpdateActionItemRequest(BaseModel):
    status: ActionItemStatus | None = None
    owner: str | None = None
    due_date: str | None = None
    verification_state: str | None = None


class CreateBusinessDocumentRequest(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=128)
    document_type: BusinessDocumentType
    title: str = Field(..., min_length=2, max_length=300)
    confidentiality: ConfidentialityLevel = ConfidentialityLevel.INTERNAL
    content: str = Field(..., min_length=1, max_length=100000)


class BusinessDocumentRecord(BaseModel):
    document_id: str
    project_id: str
    document_type: BusinessDocumentType
    title: str
    confidentiality: ConfidentialityLevel
    risk_level: CommunicationRiskLevel
    content: str
    review_warning: str | None = None
    status: str = "draft"
    revision: int = 1
    created_at: str = ""
    updated_at: str = ""


class BusinessExportRequest(BaseModel):
    export_format: str = "Markdown"
    filename: str = Field(..., min_length=1, max_length=200)
