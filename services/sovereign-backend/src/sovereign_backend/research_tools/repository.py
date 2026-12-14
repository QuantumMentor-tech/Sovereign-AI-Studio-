"""
SQLite repository for Step 55 research source sets, sources, evidence,
citations, notes, and comparisons.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.database.connection import open_connection
from sovereign_backend.research_tools.models import (
    ResearchCitationRecord,
    ResearchEvidenceRecord,
    ResearchSourceRecord,
    SourceSetRecord,
)


class ResearchToolsRepository:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn

    # ── Source Sets ──────────────────────────────────────────────────────────

    def create_source_set(self, rec: SourceSetRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_source_sets (
                    source_set_id, project_id, workspace_id, task_request_id, plan_id,
                    title, description, status, source_count, revision, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec.source_set_id,
                    rec.project_id,
                    rec.workspace_id,
                    rec.task_request_id,
                    rec.plan_id,
                    rec.title,
                    rec.description,
                    rec.status,
                    rec.source_count,
                    rec.revision,
                    rec.created_at,
                    rec.updated_at,
                ),
            )
            conn.commit()

    def get_source_set(self, source_set_id: str) -> SourceSetRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_research_source_sets WHERE source_set_id = ?",
                (source_set_id,),
            ).fetchone()
            return self._row_to_set(r) if r else None

    def list_source_sets(self, *, project_id: str | None = None, status: str | None = None) -> list[SourceSetRecord]:
        with self._connect() as conn:
            clauses: list[str] = []
            params: list[Any] = []
            if project_id:
                clauses.append("project_id = ?")
                params.append(project_id)
            if status:
                clauses.append("status = ?")
                params.append(status)
            where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
            rows = conn.execute(
                f"SELECT * FROM sovereign_research_source_sets {where} ORDER BY updated_at DESC LIMIT 100",
                tuple(params),
            ).fetchall()
            return [self._row_to_set(r) for r in rows]

    def archive_source_set(self, source_set_id: str, *, expected_revision: int, updated_at: str) -> SourceSetRecord:
        with self._connect() as conn:
            cur = conn.execute(
                """
                UPDATE sovereign_research_source_sets
                SET status = 'archived', revision = revision + 1, updated_at = ?
                WHERE source_set_id = ? AND revision = ?
                """,
                (updated_at, source_set_id, expected_revision),
            )
            if (cur.rowcount or 0) == 0:
                raise ValueError("Source set revision conflict or not found.")
            conn.commit()
        rec = self.get_source_set(source_set_id)
        assert rec is not None
        return rec

    # ── Sources ──────────────────────────────────────────────────────────────

    def add_source(self, src: ResearchSourceRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_sources (
                    source_id, source_set_id, normalized_url, display_url, hostname,
                    title, description, author, published_at, modified_at, retrieved_at,
                    content_type, content_digest, extraction_confidence, freshness_state,
                    robots_state, citation_state, revision
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    src.source_id,
                    src.source_set_id,
                    src.normalized_url,
                    src.display_url,
                    src.hostname,
                    src.title,
                    src.description,
                    src.author,
                    src.published_at,
                    src.modified_at,
                    src.retrieved_at,
                    src.content_type,
                    src.content_digest,
                    src.extraction_confidence,
                    src.freshness_state,
                    src.robots_state,
                    src.citation_state,
                    src.revision,
                ),
            )
            conn.execute(
                """
                UPDATE sovereign_research_source_sets
                SET source_count = source_count + 1, revision = revision + 1, updated_at = ?
                WHERE source_set_id = ?
                """,
                (src.retrieved_at, src.source_set_id),
            )
            conn.commit()

    def get_source(self, source_id: str) -> ResearchSourceRecord | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_research_sources WHERE source_id = ?",
                (source_id,),
            ).fetchone()
            return self._row_to_source(r) if r else None

    def list_sources(self, source_set_id: str) -> list[ResearchSourceRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_research_sources WHERE source_set_id = ? ORDER BY retrieved_at DESC LIMIT 100",
                (source_set_id,),
            ).fetchall()
            return [self._row_to_source(r) for r in rows]

    # ── Evidence ─────────────────────────────────────────────────────────────

    def add_evidence(self, ev: ResearchEvidenceRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_evidence (
                    evidence_id, source_id, claim_id, excerpt, excerpt_start_hint,
                    safe_summary, relevance, support_type, confidence, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ev.evidence_id,
                    ev.source_id,
                    ev.claim_id,
                    ev.excerpt,
                    ev.excerpt_start_hint,
                    ev.safe_summary,
                    ev.relevance,
                    ev.support_type,
                    ev.confidence,
                    ev.created_at,
                ),
            )
            conn.commit()

    def list_evidence_for_source(self, source_id: str) -> list[ResearchEvidenceRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_research_evidence WHERE source_id = ? ORDER BY created_at DESC LIMIT 200",
                (source_id,),
            ).fetchall()
            return [self._row_to_evidence(r) for r in rows]

    def total_excerpt_chars_for_source(self, source_id: str) -> int:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT COALESCE(SUM(LENGTH(excerpt)), 0) AS total FROM sovereign_research_evidence WHERE source_id = ?",
                (source_id,),
            ).fetchone()
            return int(r["total"]) if r else 0

    # ── Citations ────────────────────────────────────────────────────────────

    def add_citation(self, cit: ResearchCitationRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_citations (
                    citation_id, source_id, citation_style, author_display, title,
                    publisher, published_at, retrieved_at, display_url, locator, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cit.citation_id,
                    cit.source_id,
                    cit.citation_style,
                    cit.author_display,
                    cit.title,
                    cit.publisher,
                    cit.published_at,
                    cit.retrieved_at,
                    cit.display_url,
                    cit.locator,
                    cit.created_at,
                ),
            )
            conn.execute(
                "UPDATE sovereign_research_sources SET citation_state = 'cited' WHERE source_id = ?",
                (cit.source_id,),
            )
            conn.commit()

    def list_citations_for_set(self, source_set_id: str) -> list[ResearchCitationRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT c.* FROM sovereign_research_citations c
                JOIN sovereign_research_sources s ON c.source_id = s.source_id
                WHERE s.source_set_id = ?
                ORDER BY c.created_at DESC LIMIT 200
                """,
                (source_set_id,),
            ).fetchall()
            return [self._row_to_citation(r) for r in rows]

    # ── Notes & Comparisons ──────────────────────────────────────────────────

    def save_comparison(
        self,
        *,
        comparison_id: str,
        source_set_id: str,
        topic: str,
        source_ids: list[str],
        agreements: list[str],
        disagreements: list[str],
        date_differences: list[str],
        scope_differences: list[str],
        evidence_gaps: list[str],
        confidence: str,
        created_at: str,
    ) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_comparisons (
                    comparison_id, source_set_id, topic, source_ids_json, agreements_json,
                    disagreements_json, date_differences_json, scope_differences_json,
                    evidence_gaps_json, confidence, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    comparison_id,
                    source_set_id,
                    topic,
                    json.dumps(source_ids),
                    json.dumps(agreements),
                    json.dumps(disagreements),
                    json.dumps(date_differences),
                    json.dumps(scope_differences),
                    json.dumps(evidence_gaps),
                    confidence,
                    created_at,
                ),
            )
            conn.commit()
        return {
            "comparison_id": comparison_id,
            "source_set_id": source_set_id,
            "topic": topic,
            "source_ids": source_ids,
            "agreements": agreements,
            "disagreements": disagreements,
            "date_differences": date_differences,
            "scope_differences": scope_differences,
            "evidence_gaps": evidence_gaps,
            "confidence": confidence,
            "created_at": created_at,
        }

    def get_latest_comparison(self, source_set_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            r = conn.execute(
                "SELECT * FROM sovereign_research_comparisons WHERE source_set_id = ? ORDER BY created_at DESC LIMIT 1",
                (source_set_id,),
            ).fetchone()
            if not r:
                return None
            return {
                "comparison_id": r["comparison_id"],
                "source_set_id": r["source_set_id"],
                "topic": r["topic"],
                "source_ids": json.loads(r["source_ids_json"]),
                "agreements": json.loads(r["agreements_json"]),
                "disagreements": json.loads(r["disagreements_json"]),
                "date_differences": json.loads(r["date_differences_json"]),
                "scope_differences": json.loads(r["scope_differences_json"]),
                "evidence_gaps": json.loads(r["evidence_gaps_json"]),
                "confidence": r["confidence"],
                "created_at": r["created_at"],
            }

    def add_note(
        self,
        *,
        note_id: str,
        source_set_id: str,
        source_ids: list[str],
        title: str,
        body_markdown: str,
        contains_analysis: bool,
        created_at: str,
    ) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_research_notes (
                    note_id, source_set_id, source_ids_json, title, body_markdown,
                    contains_analysis, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    note_id,
                    source_set_id,
                    json.dumps(source_ids),
                    title,
                    body_markdown,
                    1 if contains_analysis else 0,
                    created_at,
                    created_at,
                ),
            )
            conn.commit()
        return {
            "note_id": note_id,
            "source_set_id": source_set_id,
            "source_ids": source_ids,
            "title": title,
            "body_markdown": body_markdown,
            "contains_analysis": contains_analysis,
            "created_at": created_at,
            "updated_at": created_at,
        }

    # ── Row mappers ──────────────────────────────────────────────────────────

    @staticmethod
    def _row_to_set(r: sqlite3.Row) -> SourceSetRecord:
        return SourceSetRecord(
            source_set_id=r["source_set_id"],
            project_id=r["project_id"],
            workspace_id=r["workspace_id"],
            task_request_id=r["task_request_id"],
            plan_id=r["plan_id"],
            title=r["title"],
            description=r["description"],
            status=r["status"],
            source_count=r["source_count"],
            revision=r["revision"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
        )

    @staticmethod
    def _row_to_source(r: sqlite3.Row) -> ResearchSourceRecord:
        return ResearchSourceRecord(
            source_id=r["source_id"],
            source_set_id=r["source_set_id"],
            normalized_url=r["normalized_url"],
            display_url=r["display_url"],
            hostname=r["hostname"],
            title=r["title"],
            description=r["description"],
            author=r["author"],
            published_at=r["published_at"],
            modified_at=r["modified_at"],
            retrieved_at=r["retrieved_at"],
            content_type=r["content_type"],
            content_digest=r["content_digest"],
            extraction_confidence=r["extraction_confidence"],
            freshness_state=r["freshness_state"],
            robots_state=r["robots_state"],
            citation_state=r["citation_state"],
            revision=r["revision"],
        )

    @staticmethod
    def _row_to_evidence(r: sqlite3.Row) -> ResearchEvidenceRecord:
        return ResearchEvidenceRecord(
            evidence_id=r["evidence_id"],
            source_id=r["source_id"],
            claim_id=r["claim_id"],
            excerpt=r["excerpt"],
            excerpt_start_hint=r["excerpt_start_hint"],
            safe_summary=r["safe_summary"],
            relevance=r["relevance"],
            support_type=r["support_type"],
            confidence=r["confidence"],
            created_at=r["created_at"],
        )

    @staticmethod
    def _row_to_citation(r: sqlite3.Row) -> ResearchCitationRecord:
        return ResearchCitationRecord(
            citation_id=r["citation_id"],
            source_id=r["source_id"],
            citation_style=r["citation_style"],
            author_display=r["author_display"],
            title=r["title"],
            publisher=r["publisher"],
            published_at=r["published_at"],
            retrieved_at=r["retrieved_at"],
            display_url=r["display_url"],
            locator=r["locator"],
            created_at=r["created_at"],
        )
