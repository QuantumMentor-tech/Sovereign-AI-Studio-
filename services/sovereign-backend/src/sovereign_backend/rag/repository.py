"""
SQLite repository for Step 63: RAG Context Assembly, Citations, and Memory Controls.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from sovereign_backend.database.connection import open_connection
from sovereign_backend.rag.models import (
    DEFAULT_EVIDENCE_BUDGET_RATIO,
    DEFAULT_RAG_MODE,
    HARD_MAX_EVIDENCE_BUDGET_RATIO,
    RAG_POLICY_VERSION,
    utc_now_iso,
)
from sovereign_backend.rag.settings import normalize_rag_settings


class RagRepository:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with open_connection(self.db_path) as conn:
            yield conn
            conn.commit()

    def ensure_policy_version(self) -> None:
        with self._connect() as conn:
            if not conn.execute("SELECT 1 FROM sovereign_rag_policy_versions WHERE version = ?", (RAG_POLICY_VERSION,)).fetchone():
                conn.execute(
                    "INSERT INTO sovereign_rag_policy_versions (policy_version_id, version, created_at) VALUES (?, ?, ?)",
                    (str(uuid.uuid4()), RAG_POLICY_VERSION, utc_now_iso()),
                )

    def get_settings(self, settings_id: str = "default") -> dict[str, Any]:
        self.ensure_policy_version()
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sovereign_rag_settings WHERE settings_id = ?", (settings_id,)).fetchone()
            if row is None:
                now = utc_now_iso()
                conn.execute(
                    """
                    INSERT INTO sovereign_rag_settings (
                        settings_id, default_rag_mode, allow_query_rewriting,
                        allow_external_transfer, max_evidence_budget_ratio,
                        hard_evidence_budget_ratio, revision, updated_at
                    ) VALUES (?, ?, 0, 0, ?, ?, 1, ?)
                    """,
                    (settings_id, DEFAULT_RAG_MODE, DEFAULT_EVIDENCE_BUDGET_RATIO, HARD_MAX_EVIDENCE_BUDGET_RATIO, now),
                )
                conn.commit()
                row = conn.execute("SELECT * FROM sovereign_rag_settings WHERE settings_id = ?", (settings_id,)).fetchone()
            return normalize_rag_settings(dict(row))

    def update_settings(self, settings_id: str = "default", **updates: Any) -> dict[str, Any]:
        cur = self.get_settings(settings_id)
        merged = normalize_rag_settings({**cur, **updates, "settings_id": settings_id, "updated_at": utc_now_iso()})
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_rag_settings
                SET default_rag_mode = ?, allow_query_rewriting = ?, allow_external_transfer = ?,
                    max_evidence_budget_ratio = ?, revision = ?, updated_at = ?
                WHERE settings_id = ?
                """,
                (
                    merged["default_rag_mode"],
                    1 if merged["allow_query_rewriting"] else 0,
                    1 if merged["allow_external_transfer"] else 0,
                    merged["max_evidence_budget_ratio"],
                    int(cur["revision"]) + 1,
                    merged["updated_at"],
                    settings_id,
                ),
            )
        return self.get_settings(settings_id)

    # ── Runs ─────────────────────────────────────────────────────────────────

    def create_run(self, **kwargs: Any) -> dict[str, Any]:
        rid = kwargs.get("rag_run_id") or f"rag_{uuid.uuid4().hex[:14]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_rag_runs (
                    rag_run_id, session_id, task_request_id, project_id, workspace_id,
                    rag_mode, retrieval_mode, collection_count, source_count,
                    evidence_count, memory_count, target_kind, target_id,
                    state, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, ?, 'created', ?)
                """,
                (
                    rid, kwargs.get("session_id"), kwargs.get("task_request_id"),
                    kwargs.get("project_id"), kwargs.get("workspace_id"),
                    kwargs["rag_mode"], kwargs["retrieval_mode"],
                    kwargs.get("collection_count", 0), kwargs.get("source_count", 0),
                    kwargs.get("target_kind", "local"), kwargs.get("target_id", "local-grounded"),
                    now,
                ),
            )
            conn.execute(
                "INSERT INTO sovereign_rag_run_events (event_id, rag_run_id, state, message, created_at) VALUES (?, ?, 'created', 'RAG run created', ?)",
                (f"revt_{uuid.uuid4().hex[:12]}", rid, now),
            )
        return self.get_run(rid)  # type: ignore[return-value]

    def get_run(self, rag_run_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sovereign_rag_runs WHERE rag_run_id = ?", (rag_run_id,)).fetchone()
            return dict(row) if row else None

    def list_runs(self, *, session_id: str | None = None, project_id: str | None = None) -> list[dict[str, Any]]:
        clauses: list[str] = []
        params: list[Any] = []
        if session_id:
            clauses.append("session_id = ?")
            params.append(session_id)
        if project_id:
            clauses.append("project_id = ?")
            params.append(project_id)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._connect() as conn:
            return [dict(r) for r in conn.execute(f"SELECT * FROM sovereign_rag_runs {where} ORDER BY created_at DESC", tuple(params)).fetchall()]

    def update_run(self, rag_run_id: str, **fields: Any) -> dict[str, Any]:
        cur = self.get_run(rag_run_id)
        if cur is None:
            raise KeyError(f"RAG run '{rag_run_id}' not found.")
        now = utc_now_iso()
        new_state = fields.get("state", cur["state"])
        completed = now if new_state in {"completed", "completed-with-warnings", "cancelled", "failed", "interrupted"} else cur["completed_at"]
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_rag_runs
                SET state = ?, evidence_count = ?, memory_count = ?, duration_ms = ?,
                    citation_count = ?, unsupported_claim_count = ?, warning_count = ?,
                    answer_summary_digest = ?, completed_at = ?
                WHERE rag_run_id = ?
                """,
                (
                    new_state,
                    fields.get("evidence_count", cur["evidence_count"]),
                    fields.get("memory_count", cur["memory_count"]),
                    fields.get("duration_ms", cur["duration_ms"]),
                    fields.get("citation_count", cur["citation_count"]),
                    fields.get("unsupported_claim_count", cur["unsupported_claim_count"]),
                    fields.get("warning_count", cur["warning_count"]),
                    fields.get("answer_summary_digest", cur["answer_summary_digest"]),
                    completed,
                    rag_run_id,
                ),
            )
            conn.execute(
                "INSERT INTO sovereign_rag_run_events (event_id, rag_run_id, state, message, created_at) VALUES (?, ?, ?, ?, ?)",
                (f"revt_{uuid.uuid4().hex[:12]}", rag_run_id, new_state, fields.get("event_message", ""), now),
            )
        return self.get_run(rag_run_id)  # type: ignore[return-value]

    def mark_run_interrupted(self, rag_run_id: str, message: str) -> None:
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                "UPDATE sovereign_rag_transfer_previews SET status = 'revoked', decided_at = ? WHERE rag_run_id = ? AND status = 'pending'",
                (now, rag_run_id),
            )
        self.update_run(rag_run_id, state="interrupted", event_message=message)

    # ── Context, Evidence, Claims, Citations, Validation, Transfer ───────────

    def persist_context_and_evidence(
        self,
        *,
        rag_run_id: str,
        blocks: list[dict[str, Any]],
        evidence_blocks: list[dict[str, Any]],
        memories: list[dict[str, Any]],
    ) -> None:
        with self._connect() as conn:
            for b in blocks:
                conn.execute(
                    """
                    INSERT INTO sovereign_rag_context_blocks (
                        context_block_id, rag_run_id, block_type, source_reference,
                        trust_level, token_estimate, priority, inclusion_reason,
                        content_digest, position
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        b["context_block_id"], rag_run_id, b["block_type"], b["source_reference"],
                        b["trust_level"], b["token_estimate"], b["priority"], b["inclusion_reason"],
                        b["content_digest"], b["position"],
                    ),
                )
            for ev in evidence_blocks:
                conn.execute(
                    """
                    INSERT INTO sovereign_rag_evidence_blocks (
                        evidence_block_id, rag_run_id, retrieval_chunk_id, collection_id,
                        source_id, source_revision_id, source_title, source_format,
                        heading_path, source_locator_json, evidence_text, content_digest,
                        retrieval_mode, retrieval_rank, retrieval_scores_json,
                        freshness_state, sensitivity, injection_state, included,
                        exclusion_reason, token_estimate, selected_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ev["evidence_block_id"], rag_run_id, ev["retrieval_chunk_id"],
                        ev["collection_id"], ev["source_id"], ev["source_revision_id"],
                        ev["source_title"], ev["source_format"], ev["heading_path"],
                        json.dumps(ev["source_locator"]), ev["evidence_text"], ev["content_digest"],
                        ev["retrieval_mode"], ev["retrieval_rank"], json.dumps(ev["retrieval_scores"]),
                        ev["freshness_state"], ev["sensitivity"], ev["injection_state"],
                        1 if ev["included"] else 0, ev.get("exclusion_reason"),
                        ev["token_estimate"], ev["selected_at"],
                    ),
                )
            for m in memories:
                conn.execute(
                    """
                    INSERT INTO sovereign_rag_memory_selections (
                        selection_id, rag_run_id, memory_source, memory_id,
                        included, reason, token_estimate
                    ) VALUES (?, ?, ?, ?, 1, ?, ?)
                    """,
                    (f"rmem_{uuid.uuid4().hex[:12]}", rag_run_id, m["memory_source"], m["memory_id"], m["reason"], m["token_estimate"]),
                )

    def persist_claims_citations_validation(
        self,
        *,
        rag_run_id: str,
        claims: list[dict[str, Any]],
        citations: list[dict[str, Any]],
        validation: dict[str, Any],
    ) -> None:
        now = utc_now_iso()
        cit_by_label = {c["citation_label"]: c for c in citations}
        with self._connect() as conn:
            for c in citations:
                conn.execute(
                    """
                    INSERT INTO sovereign_rag_citations (
                        citation_id, rag_run_id, citation_label, source_id,
                        source_revision_id, retrieval_chunk_id, source_title,
                        source_locator_json, evidence_block_id, excerpt_digest,
                        freshness_state, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        c["citation_id"], rag_run_id, c["citation_label"], c["source_id"],
                        c["source_revision_id"], c["retrieval_chunk_id"], c["source_title"],
                        json.dumps(c["source_locator"]), c["evidence_block_id"],
                        c["excerpt_digest"], c["freshness_state"], c["created_at"],
                    ),
                )
            for clm in claims:
                conn.execute(
                    """
                    INSERT INTO sovereign_rag_claims (
                        claim_id, rag_run_id, claim_text, claim_type, support_state, confidence
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (clm["claim_id"], rag_run_id, clm["claim_text"], clm["claim_type"], clm["support_state"], clm["confidence"]),
                )
                for lbl in clm.get("citation_labels") or []:
                    cit = cit_by_label.get(lbl)
                    if cit:
                        conn.execute(
                            "INSERT INTO sovereign_rag_claim_citations (id, rag_run_id, claim_id, citation_id, citation_label) VALUES (?, ?, ?, ?, ?)",
                            (f"rcc_{uuid.uuid4().hex[:12]}", rag_run_id, clm["claim_id"], cit["citation_id"], lbl),
                        )
            conn.execute(
                """
                INSERT INTO sovereign_rag_validation_results (
                    validation_id, rag_run_id, valid, citation_count,
                    unsupported_claim_count, contradiction_count,
                    warnings_json, errors_json, validated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"rval_{uuid.uuid4().hex[:12]}", rag_run_id,
                    1 if validation["valid"] else 0, validation["citation_count"],
                    validation["unsupported_claim_count"], validation["contradiction_count"],
                    json.dumps(validation["warnings"]), json.dumps(validation["errors"]), now,
                ),
            )

    def create_transfer_preview(self, preview: dict[str, Any]) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sovereign_rag_transfer_previews (
                    preview_id, rag_run_id, provider, model, source_count, evidence_count,
                    memory_categories_json, sensitivity, approx_chars, approx_tokens,
                    estimated_cost_usd, redaction_results_json, blocked_content_json,
                    evidence_digest, status, expires_at, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
                """,
                (
                    preview["preview_id"], preview["rag_run_id"], preview["provider"],
                    preview["model"], preview["source_count"], preview["evidence_count"],
                    json.dumps(preview["memory_categories"]), preview["sensitivity"],
                    preview["approx_chars"], preview["approx_tokens"], preview["estimated_cost_usd"],
                    json.dumps(preview["redaction_results"]), json.dumps(preview["blocked_content"]),
                    preview["evidence_digest"], preview["expires_at"], preview["created_at"],
                ),
            )
        return self.get_transfer_preview(preview["rag_run_id"])  # type: ignore[return-value]

    def get_transfer_preview(self, rag_run_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sovereign_rag_transfer_previews WHERE rag_run_id = ? ORDER BY created_at DESC LIMIT 1", (rag_run_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["memory_categories"] = json.loads(d.pop("memory_categories_json", "[]") or "[]")
            d["redaction_results"] = json.loads(d.pop("redaction_results_json", "[]") or "[]")
            d["blocked_content"] = json.loads(d.pop("blocked_content_json", "[]") or "[]")
            return d

    def update_transfer_preview_status(self, preview_id: str, status: str) -> None:
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                "UPDATE sovereign_rag_transfer_previews SET status = ?, decided_at = ? WHERE preview_id = ?",
                (status, now, preview_id),
            )

    def get_evidence(self, rag_run_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM sovereign_rag_evidence_blocks WHERE rag_run_id = ? ORDER BY retrieval_rank ASC", (rag_run_id,)).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["source_locator"] = json.loads(d.pop("source_locator_json", "{}") or "{}")
                d["retrieval_scores"] = json.loads(d.pop("retrieval_scores_json", "{}") or "{}")
                d["included"] = bool(d["included"])
                out.append(d)
            return out

    def get_context_blocks(self, rag_run_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            return [dict(r) for r in conn.execute("SELECT * FROM sovereign_rag_context_blocks WHERE rag_run_id = ? ORDER BY position ASC", (rag_run_id,)).fetchall()]

    def get_claims(self, rag_run_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            claims = [dict(r) for r in conn.execute("SELECT * FROM sovereign_rag_claims WHERE rag_run_id = ?", (rag_run_id,)).fetchall()]
            for clm in claims:
                lbls = conn.execute("SELECT citation_label FROM sovereign_rag_claim_citations WHERE claim_id = ?", (clm["claim_id"],)).fetchall()
                clm["citation_labels"] = [x["citation_label"] for x in lbls]
            return claims

    def get_citations(self, rag_run_id: str) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM sovereign_rag_citations WHERE rag_run_id = ? ORDER BY citation_label ASC", (rag_run_id,)).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["source_locator"] = json.loads(d.pop("source_locator_json", "{}") or "{}")
                out.append(d)
            return out

    def get_validation(self, rag_run_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sovereign_rag_validation_results WHERE rag_run_id = ? ORDER BY validated_at DESC LIMIT 1", (rag_run_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["valid"] = bool(d["valid"])
            d["warnings"] = json.loads(d.pop("warnings_json", "[]") or "[]")
            d["errors"] = json.loads(d.pop("errors_json", "[]") or "[]")
            return d

    def record_export(self, *, rag_run_id: str, export_format: str, citation_count: int, content_digest: str) -> dict[str, Any]:
        eid = f"rexp_{uuid.uuid4().hex[:12]}"
        now = utc_now_iso()
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO sovereign_rag_exports (export_id, rag_run_id, export_format, citation_count, content_digest, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (eid, rag_run_id, export_format, citation_count, content_digest, now),
            )
            row = conn.execute("SELECT * FROM sovereign_rag_exports WHERE export_id = ?", (eid,)).fetchone()
            return dict(row)
