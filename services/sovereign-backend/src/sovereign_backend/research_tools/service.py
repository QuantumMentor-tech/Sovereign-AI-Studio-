"""
Unified ResearchToolsService facade for Step 55.
"""
from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from sovereign_backend.research_tools.citations import build_citation_record, format_citation_text
from sovereign_backend.research_tools.comparison import compare_sources_data
from sovereign_backend.research_tools.evidence import build_evidence_table_rows, validate_evidence_excerpt
from sovereign_backend.research_tools.models import (
    CONFIDENCE_LEVELS,
    ResearchCitationRecord,
    ResearchEvidenceRecord,
    ResearchSourceRecord,
    SourceSetRecord,
    utc_now_iso,
)
from sovereign_backend.research_tools.notes import validate_research_note
from sovereign_backend.research_tools.repository import ResearchToolsRepository
from sovereign_backend.research_tools.source_sets import assert_source_set_writable
from sovereign_backend.research_tools.sources import compute_freshness_state


class ResearchToolsService:
    def __init__(self, db_path: str | Path) -> None:
        self.repo = ResearchToolsRepository(db_path)

    def create_source_set(
        self,
        *,
        project_id: str,
        title: str,
        description: str = "",
        workspace_id: str | None = None,
        task_request_id: str | None = None,
        plan_id: str | None = None,
    ) -> SourceSetRecord:
        clean_title = title.strip()[:300]
        if not clean_title:
            raise ValueError("Source set title is required.")
        now = utc_now_iso()
        rec = SourceSetRecord(
            source_set_id=f"srcset_{uuid.uuid4().hex[:12]}",
            project_id=project_id,
            workspace_id=workspace_id,
            task_request_id=task_request_id,
            plan_id=plan_id,
            title=clean_title,
            description=description.strip()[:2000],
            status="active",
            source_count=0,
            revision=1,
            created_at=now,
            updated_at=now,
        )
        self.repo.create_source_set(rec)
        return rec

    def archive_source_set(self, source_set_id: str, *, expected_revision: int) -> SourceSetRecord:
        return self.repo.archive_source_set(
            source_set_id,
            expected_revision=expected_revision,
            updated_at=utc_now_iso(),
        )

    def add_source(
        self,
        *,
        source_set_id: str,
        normalized_url: str,
        display_url: str,
        hostname: str,
        title: str,
        description: str = "",
        author: str = "unknown",
        published_at: str | None = None,
        modified_at: str | None = None,
        content_type: str,
        content_digest: str,
        extraction_confidence: str = "unknown",
        robots_state: str = "unknown",
    ) -> ResearchSourceRecord:
        ss = self.repo.get_source_set(source_set_id)
        if ss is None:
            raise LookupError(f"Source set '{source_set_id}' not found.")
        assert_source_set_writable(ss)
        now = utc_now_iso()
        freshness = compute_freshness_state(
            published_at=published_at,
            modified_at=modified_at,
            retrieved_at=now,
        )
        src = ResearchSourceRecord(
            source_id=f"rsrc_{uuid.uuid4().hex[:12]}",
            source_set_id=source_set_id,
            normalized_url=normalized_url,
            display_url=display_url,
            hostname=hostname,
            title=title[:500],
            description=description[:1000],
            author=author[:200] or "unknown",
            published_at=published_at,
            modified_at=modified_at,
            retrieved_at=now,
            content_type=content_type,
            content_digest=content_digest,
            extraction_confidence=extraction_confidence if extraction_confidence in CONFIDENCE_LEVELS else "unknown",
            freshness_state=freshness,
            robots_state=robots_state,
            citation_state="pending",
            revision=1,
        )
        self.repo.add_source(src)
        return src

    def add_evidence(
        self,
        *,
        source_id: str,
        claim_id: str,
        excerpt: str,
        support_type: str = "context",
        confidence: str = "medium",
        relevance: str = "medium",
        safe_summary: str = "",
        excerpt_start_hint: str | None = None,
    ) -> ResearchEvidenceRecord:
        src = self.repo.get_source(source_id)
        if src is None:
            raise LookupError(f"Source '{source_id}' not found.")
        existing_chars = self.repo.total_excerpt_chars_for_source(source_id)
        clean_excerpt = validate_evidence_excerpt(
            excerpt=excerpt,
            support_type=support_type,
            existing_chars_for_source=existing_chars,
        )
        ev = ResearchEvidenceRecord(
            evidence_id=f"reved_{uuid.uuid4().hex[:12]}",
            source_id=source_id,
            claim_id=claim_id.strip()[:200],
            excerpt=clean_excerpt,
            excerpt_start_hint=excerpt_start_hint[:120] if excerpt_start_hint else None,
            safe_summary=safe_summary.strip()[:500],
            relevance=relevance if relevance in {"high", "medium", "low"} else "medium",
            support_type=support_type,
            confidence=confidence if confidence in CONFIDENCE_LEVELS else "medium",
            created_at=utc_now_iso(),
        )
        self.repo.add_evidence(ev)
        return ev

    def create_citation(
        self,
        *,
        source_id: str,
        style: str = "plain",
        locator: str = "",
    ) -> ResearchCitationRecord:
        src = self.repo.get_source(source_id)
        if src is None:
            raise LookupError(f"Source '{source_id}' not found.")
        cit = build_citation_record(
            citation_id=f"rcit_{uuid.uuid4().hex[:12]}",
            source=src,
            style=style,
            locator=locator,
            created_at=utc_now_iso(),
        )
        self.repo.add_citation(cit)
        return cit

    def list_citations(self, source_set_id: str) -> list[ResearchCitationRecord]:
        cits = self.repo.list_citations_for_set(source_set_id)
        for c in cits:
            c.formatted_text = format_citation_text(c)
        return cits

    def build_evidence_table(self, source_set_id: str) -> list[dict[str, Any]]:
        sources = self.repo.list_sources(source_set_id)
        ev_map = {s.source_id: self.repo.list_evidence_for_source(s.source_id) for s in sources}
        return build_evidence_table_rows(sources=sources, evidence_by_source=ev_map)

    def compare_sources(self, *, source_set_id: str, topic: str) -> dict[str, Any]:
        sources = self.repo.list_sources(source_set_id)
        ev_map = {s.source_id: self.repo.list_evidence_for_source(s.source_id) for s in sources}
        result = compare_sources_data(topic=topic, sources=sources, evidence_by_source=ev_map)
        return self.repo.save_comparison(
            comparison_id=f"rcmp_{uuid.uuid4().hex[:12]}",
            source_set_id=source_set_id,
            topic=result["topic"],
            source_ids=result["source_ids"],
            agreements=result["agreements"],
            disagreements=result["disagreements"],
            date_differences=result["date_differences"],
            scope_differences=result["scope_differences"],
            evidence_gaps=result["evidence_gaps"],
            confidence=result["confidence"],
            created_at=utc_now_iso(),
        )

    def add_note(
        self,
        *,
        source_set_id: str,
        source_ids: list[str],
        title: str,
        body_markdown: str,
        contains_analysis: bool = True,
    ) -> dict[str, Any]:
        ss = self.repo.get_source_set(source_set_id)
        if ss is None:
            raise LookupError(f"Source set '{source_set_id}' not found.")
        clean_title, clean_body = validate_research_note(
            title=title, body_markdown=body_markdown, source_ids=source_ids
        )
        return self.repo.add_note(
            note_id=f"rnote_{uuid.uuid4().hex[:12]}",
            source_set_id=source_set_id,
            source_ids=source_ids,
            title=clean_title,
            body_markdown=clean_body,
            contains_analysis=contains_analysis,
            created_at=utc_now_iso(),
        )
