"""
Domain models, limits, and state definitions for Step 55: Research Tools.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

SOURCE_SET_STATUSES: frozenset[str] = frozenset({"active", "archived"})
SUPPORT_TYPES: frozenset[str] = frozenset({"supports", "contradicts", "context", "uncertain"})
FRESHNESS_STATES: frozenset[str] = frozenset({"current", "possibly-stale", "stale", "unknown"})
CITATION_STYLES: frozenset[str] = frozenset({"plain", "markdown"})
CONFIDENCE_LEVELS: frozenset[str] = frozenset({"high", "medium", "low", "unknown"})

MAX_SOURCES_PER_SET = 100
MAX_EXCERPT_CHARS = 1000
MAX_EXCERPTS_PER_SOURCE = 10_000


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class SourceSetRecord:
    source_set_id: str
    project_id: str
    workspace_id: str | None
    task_request_id: str | None
    plan_id: str | None
    title: str
    description: str
    status: str
    source_count: int
    revision: int
    created_at: str
    updated_at: str

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "source_set_id": self.source_set_id,
            "project_id": self.project_id,
            "workspace_id": self.workspace_id,
            "task_request_id": self.task_request_id,
            "plan_id": self.plan_id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "source_count": self.source_count,
            "revision": self.revision,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


@dataclass
class ResearchSourceRecord:
    source_id: str
    source_set_id: str
    normalized_url: str
    display_url: str
    hostname: str
    title: str
    description: str
    author: str
    published_at: str | None
    modified_at: str | None
    retrieved_at: str
    content_type: str
    content_digest: str
    extraction_confidence: str
    freshness_state: str
    robots_state: str
    citation_state: str
    revision: int

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "source_id": self.source_id,
            "source_set_id": self.source_set_id,
            "normalized_url": self.normalized_url,
            "display_url": self.display_url,
            "hostname": self.hostname,
            "title": self.title,
            "description": self.description,
            "author": self.author,
            "published_at": self.published_at,
            "modified_at": self.modified_at,
            "retrieved_at": self.retrieved_at,
            "content_type": self.content_type,
            "content_digest": self.content_digest,
            "extraction_confidence": self.extraction_confidence,
            "freshness_state": self.freshness_state,
            "robots_state": self.robots_state,
            "citation_state": self.citation_state,
            "revision": self.revision,
        }


@dataclass
class ResearchEvidenceRecord:
    evidence_id: str
    source_id: str
    claim_id: str
    excerpt: str
    excerpt_start_hint: str | None
    safe_summary: str
    relevance: str
    support_type: str
    confidence: str
    created_at: str

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "evidence_id": self.evidence_id,
            "source_id": self.source_id,
            "claim_id": self.claim_id,
            "excerpt": self.excerpt,
            "excerpt_start_hint": self.excerpt_start_hint,
            "safe_summary": self.safe_summary,
            "relevance": self.relevance,
            "support_type": self.support_type,
            "confidence": self.confidence,
            "created_at": self.created_at,
        }


@dataclass
class ResearchCitationRecord:
    citation_id: str
    source_id: str
    citation_style: str
    author_display: str
    title: str
    publisher: str
    published_at: str | None
    retrieved_at: str
    display_url: str
    locator: str
    created_at: str
    formatted_text: str = ""

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "citation_id": self.citation_id,
            "source_id": self.source_id,
            "citation_style": self.citation_style,
            "author_display": self.author_display,
            "title": self.title,
            "publisher": self.publisher,
            "published_at": self.published_at,
            "retrieved_at": self.retrieved_at,
            "display_url": self.display_url,
            "locator": self.locator,
            "created_at": self.created_at,
            "formatted_text": self.formatted_text,
        }
