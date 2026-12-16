"""
Local email-draft builder and subject/body review helpers for Step 67.
"""
from __future__ import annotations

import html
import re
import uuid
from datetime import datetime, timezone

from sovereign_backend.agents.business_agent.models import (
    BusinessEmailDraftRecord,
    CommunicationRiskLevel,
    CreateEmailDraftRequest,
    EmailDraftStatus,
)
from sovereign_backend.agents.business_agent.recipients import normalize_recipients

_CRED_RE = re.compile(r"(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|BEGIN\s+PRIVATE\s+KEY)", re.IGNORECASE)


def build_email_draft(
    req: CreateEmailDraftRequest,
    *,
    risk_level: CommunicationRiskLevel,
) -> BusinessEmailDraftRecord:
    now = datetime.now(timezone.utc).isoformat()
    safe_html = f"<pre>{html.escape(req.plain_text_body)}</pre>"
    return BusinessEmailDraftRecord(
        business_email_draft_id=f"beml-{uuid.uuid4().hex[:12]}",
        project_id=req.project_id,
        source_message_id=req.source_message_id,
        thread_references=req.thread_references,
        draft_type=req.draft_type,
        to=normalize_recipients(req.to),
        cc=normalize_recipients(req.cc),
        bcc=normalize_recipients(req.bcc),
        subject=req.subject,
        plain_text_body=req.plain_text_body,
        safe_html_body=safe_html,
        attachment_references=req.attachment_references,
        confidentiality=req.confidentiality,
        risk_level=risk_level,
        recipient_review_state="pending",
        content_review_state="pending",
        status=EmailDraftStatus.DRAFT,
        revision=1,
        created_at=now,
        updated_at=now,
    )


def review_subject_and_body(subject: str, body: str) -> tuple[list[str], list[str]]:
    subject_warnings: list[str] = []
    body_warnings: list[str] = []
    if not subject.strip():
        subject_warnings.append("Subject is empty.")
    if subject.isupper() and len(subject) > 6:
        subject_warnings.append("Subject uses excessive capitalization.")
    if _CRED_RE.search(subject):
        subject_warnings.append("Credential-like string detected in subject.")
    if _CRED_RE.search(body):
        body_warnings.append("Credential-like string detected in body.")
    if "<script" in body.lower() or "tracking pixel" in body.lower():
        body_warnings.append("Unsafe HTML or tracking reference detected in body.")
    return subject_warnings, body_warnings
