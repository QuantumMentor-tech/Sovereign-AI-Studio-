"""
Unified SessionMemoryService facade for Step 58.
Strictly session-scoped; default mode is history-only.
"""
from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from sovereign_backend.memory.models import (
    COMPACTION_POLICIES,
    CONFLICT_RESOLUTION_STATES,
    DEFAULT_MEMORY_MODE,
    MAX_SUMMARY_TEXT_CHARS,
    MEMORY_MODES,
    utc_now_iso,
)
from sovereign_backend.memory.repository import SessionMemoryRepository
from sovereign_backend.memory.sensitivity import (
    MemorySensitivityError,
    scan_memory_text,
    validate_memory_type,
)
from sovereign_backend.memory.session import (
    assemble_session_context,
    export_session_memory_bundle,
    extract_deterministic_candidates,
)


class SessionMemoryService:
    def __init__(self, db_path: str | Path) -> None:
        self.repo = SessionMemoryRepository(db_path)

    def get_or_default_settings(
        self,
        session_id: str,
        *,
        project_id: str = "default",
        workspace_id: str | None = None,
    ) -> dict[str, Any]:
        existing = self.repo.get_settings(session_id)
        if existing is not None:
            return existing
        return {
            "session_id": session_id,
            "project_id": project_id,
            "workspace_id": workspace_id,
            "memory_mode": DEFAULT_MEMORY_MODE,
            "compaction_policy": "manual",
            "external_extraction": False,
            "retention_days": 30,
            "archived": False,
            "revision": 1,
            "updated_at": utc_now_iso(),
        }

    def update_settings(
        self,
        session_id: str,
        *,
        project_id: str,
        workspace_id: str | None = None,
        memory_mode: str,
        compaction_policy: str = "manual",
        external_extraction: bool = False,
        retention_days: int = 30,
        archived: bool = False,
    ) -> dict[str, Any]:
        if memory_mode not in MEMORY_MODES:
            raise ValueError(f"Unsupported memory_mode '{memory_mode}'.")
        if compaction_policy not in COMPACTION_POLICIES:
            raise ValueError(f"Unsupported compaction_policy '{compaction_policy}'.")
        if external_extraction:
            raise PermissionError("External-provider memory extraction is disabled in Step 58.")
        return self.repo.upsert_settings({
            "session_id": session_id,
            "project_id": project_id,
            "workspace_id": workspace_id,
            "memory_mode": memory_mode,
            "compaction_policy": compaction_policy,
            "external_extraction": False,
            "retention_days": max(1, min(retention_days, 365)),
            "archived": archived,
            "updated_at": utc_now_iso(),
        })

    def extract_candidates(
        self,
        session_id: str,
        *,
        project_id: str,
        workspace_id: str | None = None,
        messages: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        settings = self.get_or_default_settings(session_id, project_id=project_id, workspace_id=workspace_id)
        if settings["archived"]:
            raise PermissionError("Cannot extract memory candidates for an archived session.")
        if settings["memory_mode"] != "structured-session-memory":
            raise PermissionError("Structured session memory must be enabled before extracting candidates.")

        raw_cands = extract_deterministic_candidates(messages=messages)
        now = utc_now_iso()
        saved: list[dict[str, Any]] = []
        for c in raw_cands:
            validate_memory_type(c["memory_type"])
            _, blocks = scan_memory_text(c["safe_summary"])
            if blocks:
                continue
            rec = {
                "candidate_id": f"mcand_{uuid.uuid4().hex[:12]}",
                "project_id": project_id,
                "workspace_id": workspace_id,
                "session_id": session_id,
                **c,
                "status": "candidate",
                "revision": 1,
                "created_at": now,
                "updated_at": now,
                "expires_at": None,
            }
            self.repo.create_candidate(rec)
            saved.append(rec)
        return saved

    def approve_candidate(
        self,
        session_id: str,
        candidate_id: str,
        *,
        expected_revision: int,
        edited_title: str | None = None,
        edited_summary: str | None = None,
    ) -> dict[str, Any]:
        cand = self.repo.get_candidate(session_id, candidate_id)
        if cand is None:
            raise LookupError("Candidate not found in this session.")
        title = (edited_title or cand["title"]).strip()[:200]
        summary = (edited_summary or cand["safe_summary"]).strip()[:2000]
        validate_memory_type(cand["memory_type"])
        _, blocks = scan_memory_text(f"{title}\n{summary}")
        if blocks:
            raise MemorySensitivityError(f"Blocked memory content: {', '.join(blocks)}")

        now = utc_now_iso()
        self.repo.update_candidate_state(
            session_id, candidate_id, status="approved", expected_revision=expected_revision, updated_at=now
        )

        # Conflict check against existing approved items of same type
        existing_items = self.repo.list_items(session_id, status="approved")
        item_id = f"mem_{uuid.uuid4().hex[:12]}"
        item = {
            "memory_item_id": item_id,
            "project_id": cand["project_id"],
            "workspace_id": cand["workspace_id"],
            "session_id": session_id,
            "memory_type": cand["memory_type"],
            "title": title,
            "safe_summary": summary,
            "structured_value": cand["structured_value"],
            "source_message_ids": cand["source_message_ids"],
            "source_execution_ids": [],
            "source_artifact_ids": [],
            "confidence": cand["confidence"],
            "verification_state": "user-verified",
            "sensitivity_category": cand["sensitivity_category"],
            "status": "approved",
            "revision": 1,
            "created_at": now,
            "updated_at": now,
            "expires_at": cand["expires_at"],
        }
        self.repo.create_item(item)

        for ex in existing_items:
            if ex["memory_type"] == item["memory_type"] and ex["safe_summary"] != item["safe_summary"]:
                self.repo.create_conflict({
                    "conflict_id": f"mconf_{uuid.uuid4().hex[:12]}",
                    "session_id": session_id,
                    "memory_item_ids": [ex["memory_item_id"], item_id],
                    "conflict_type": f"{item['memory_type']}-divergence",
                    "safe_summary": f"Two {item['memory_type']} items may conflict in session '{session_id}'.",
                    "resolution_state": "unresolved",
                    "winning_item_id": None,
                    "created_at": now,
                    "resolved_at": None,
                })
                break

        return item

    def reject_candidate(self, session_id: str, candidate_id: str, *, expected_revision: int) -> dict[str, Any]:
        return self.repo.update_candidate_state(
            session_id, candidate_id, status="rejected", expected_revision=expected_revision, updated_at=utc_now_iso()
        )

    def edit_item(
        self,
        session_id: str,
        memory_item_id: str,
        *,
        expected_revision: int,
        title: str | None = None,
        safe_summary: str | None = None,
    ) -> dict[str, Any]:
        if safe_summary is not None:
            _, blocks = scan_memory_text(safe_summary)
            if blocks:
                raise MemorySensitivityError(f"Blocked memory content: {', '.join(blocks)}")
        return self.repo.update_item(
            session_id,
            memory_item_id,
            expected_revision=expected_revision,
            title=title[:200] if title is not None else None,
            safe_summary=safe_summary[:2000] if safe_summary is not None else None,
            updated_at=utc_now_iso(),
        )

    def delete_item(self, session_id: str, memory_item_id: str, *, expected_revision: int) -> dict[str, Any]:
        return self.repo.update_item(
            session_id,
            memory_item_id,
            expected_revision=expected_revision,
            status="deleted",
            updated_at=utc_now_iso(),
        )

    def mark_contradicted(self, session_id: str, memory_item_id: str, *, expected_revision: int) -> dict[str, Any]:
        return self.repo.update_item(
            session_id,
            memory_item_id,
            expected_revision=expected_revision,
            verification_state="contradicted",
            updated_at=utc_now_iso(),
        )

    def create_summary(
        self,
        session_id: str,
        *,
        covered_message_start: int,
        covered_message_end: int,
        summary_text: str,
        summarizer_kind: str = "deterministic",
        key_decisions: list[str] | None = None,
        key_constraints: list[str] | None = None,
        unresolved_questions: list[str] | None = None,
        active_action_items: list[str] | None = None,
        source_message_ids: list[str] | None = None,
    ) -> dict[str, Any]:
        if summarizer_kind not in {"deterministic", "local-model", "manual"}:
            raise ValueError("Unsupported summarizer_kind.")
        _, blocks = scan_memory_text(summary_text)
        if blocks:
            raise MemorySensitivityError(f"Summary contains blocked content: {', '.join(blocks)}")

        prior = self.repo.list_summaries(session_id)
        next_rev = (prior[0]["summary_revision"] + 1) if prior else 1
        sm = {
            "summary_id": f"msum_{uuid.uuid4().hex[:12]}",
            "session_id": session_id,
            "covered_message_start": covered_message_start,
            "covered_message_end": covered_message_end,
            "summary_text": summary_text.strip()[:MAX_SUMMARY_TEXT_CHARS],
            "key_decisions": (key_decisions or [])[:50],
            "key_constraints": (key_constraints or [])[:50],
            "unresolved_questions": (unresolved_questions or [])[:50],
            "active_action_items": (active_action_items or [])[:100],
            "source_message_ids": (source_message_ids or [])[:500],
            "summarizer_kind": summarizer_kind,
            "summary_revision": next_rev,
            "superseded": False,
            "created_at": utc_now_iso(),
        }
        return self.repo.create_summary(sm)

    def compact_session(
        self,
        session_id: str,
        *,
        covered_message_start: int,
        covered_message_end: int,
        summary_text: str,
        preserved_recent_count: int = 4,
    ) -> dict[str, Any]:
        sm = self.create_summary(
            session_id,
            covered_message_start=covered_message_start,
            covered_message_end=covered_message_end,
            summary_text=summary_text,
            summarizer_kind="deterministic",
        )
        cmp = {
            "compaction_id": f"mcmp_{uuid.uuid4().hex[:12]}",
            "session_id": session_id,
            "summary_id": sm["summary_id"],
            "covered_message_start": covered_message_start,
            "covered_message_end": covered_message_end,
            "preserved_recent_count": max(1, preserved_recent_count),
            "compaction_policy": "manual",
            "original_messages_kept": True,
            "created_at": utc_now_iso(),
        }
        self.repo.create_compaction(cmp)
        return {"compaction": cmp, "summary": sm}

    def preview_context(
        self,
        session_id: str,
        *,
        system_instructions: str = "",
        task_context: str = "",
        recent_messages: list[dict[str, Any]] | None = None,
        current_user_message: str = "",
        max_input_tokens: int = 4096,
        reserved_output_tokens: int = 512,
    ) -> dict[str, Any]:
        items = self.repo.list_items(session_id)
        summaries = self.repo.list_summaries(session_id)
        latest = next((s for s in summaries if not s["superseded"]), None)
        conflicts = self.repo.list_conflicts(session_id)
        conflicting_ids: set[str] = set()
        for c in conflicts:
            if c["resolution_state"] == "unresolved":
                conflicting_ids.update(c["memory_item_ids"])
        return assemble_session_context(
            session_id=session_id,
            system_instructions=system_instructions,
            task_context=task_context,
            memory_items=items,
            latest_summary=latest,
            recent_messages=recent_messages or [],
            current_user_message=current_user_message,
            max_input_tokens=max_input_tokens,
            reserved_output_tokens=reserved_output_tokens,
            conflicting_item_ids=conflicting_ids,
        )

    def resolve_conflict(
        self,
        session_id: str,
        conflict_id: str,
        *,
        resolution_state: str,
        winning_item_id: str | None = None,
    ) -> dict[str, Any]:
        if resolution_state not in CONFLICT_RESOLUTION_STATES:
            raise ValueError("Invalid conflict resolution_state.")
        return self.repo.resolve_conflict(
            session_id,
            conflict_id,
            resolution_state=resolution_state,
            winning_item_id=winning_item_id,
            resolved_at=utc_now_iso(),
        )

    def export_memory(self, session_id: str, *, export_format: str = "json") -> dict[str, Any]:
        items = self.repo.list_items(session_id)
        summaries = self.repo.list_summaries(session_id)
        conflicts = self.repo.list_conflicts(session_id)
        bundle = export_session_memory_bundle(
            session_id=session_id,
            export_format=export_format,
            items=items,
            summaries=summaries,
            conflicts=conflicts,
        )
        self.repo.record_export({
            "export_id": f"mexp_{uuid.uuid4().hex[:12]}",
            "session_id": session_id,
            "export_format": bundle["export_format"],
            "item_count": bundle["item_count"],
            "summary_count": bundle["summary_count"],
            "content_digest": bundle["content_digest"],
            "created_at": utc_now_iso(),
        })
        return bundle
