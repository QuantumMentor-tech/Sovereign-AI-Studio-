"""
Bounded SEO audit helper for Step 69 (no unrestricted crawl, no JS execution, no site mutation).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.agents.marketing_agent.models import CreateSeoAuditRequest


def run_bounded_seo_audit(
    req: CreateSeoAuditRequest,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    now = datetime.now(timezone.utc).isoformat()
    audit_id = f"mseo-{uuid.uuid4().hex[:12]}"
    findings: list[dict[str, Any]] = []

    if not req.title.strip():
        findings.append(
            {
                "finding_id": f"mfind-{uuid.uuid4().hex[:12]}",
                "audit_id": audit_id,
                "category": "title",
                "severity": "high",
                "description": "Page title is missing in audited sample.",
                "recommendation": "Provide a clear, descriptive page title.",
                "created_at": now,
            }
        )
    if not req.meta_description.strip():
        findings.append(
            {
                "finding_id": f"mfind-{uuid.uuid4().hex[:12]}",
                "audit_id": audit_id,
                "category": "meta-description",
                "severity": "medium",
                "description": "Meta description is missing in audited sample.",
                "recommendation": "Draft a concise, accurate meta description.",
                "created_at": now,
            }
        )
    if not req.headings:
        findings.append(
            {
                "finding_id": f"mfind-{uuid.uuid4().hex[:12]}",
                "audit_id": audit_id,
                "category": "headings",
                "severity": "medium",
                "description": "No heading structure detected in audited sample.",
                "recommendation": "Add semantic H1/H2 headings for accessibility and clarity.",
                "created_at": now,
            }
        )

    audit = {
        "audit_id": audit_id,
        "project_id": req.project_id,
        "audited_source": req.audited_source,
        "audit_scope": "bounded-sample",
        "pages_reviewed": req.pages_reviewed,
        "crawl_limitations": "Bounded sample only; no unrestricted crawl or JS execution performed.",
        "status": "completed",
        "created_at": now,
    }
    return audit, findings
