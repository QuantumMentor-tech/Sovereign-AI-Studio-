"""
Service layer for Step 60: Project and Workspace Memory.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from sovereign_backend.memory.project.categories import (
    get_category_spec,
    validate_context_eligibility,
    validate_priority,
    validate_source_type,
)
from sovereign_backend.memory.project.conflicts import classify_project_conflict
from sovereign_backend.memory.project.context_assembly import assemble_project_context_sections
from sovereign_backend.memory.project.decisions import assert_decision_mutable, validate_adr_status
from sovereign_backend.memory.project.export import build_project_export
from sovereign_backend.memory.project.importer import evaluate_project_import
from sovereign_backend.memory.project.manual_creation import validate_manual_payload
from sovereign_backend.memory.project.ownership import assert_immutable_ownership, validate_ownership
from sovereign_backend.memory.project.promotion import validate_session_item_for_project
from sovereign_backend.memory.project.repository import ProjectMemoryRepository
from sovereign_backend.memory.project.selection import select_project_memories
from sovereign_backend.memory.project.staleness import evaluate_item_staleness
from sovereign_backend.memory.service import SessionMemoryService

logger = logging.getLogger(__name__)


class ProjectMemoryService:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.repo = ProjectMemoryRepository(self.db_path)
        self.session_memory = SessionMemoryService(self.db_path)

    # ── Settings & Archive ───────────────────────────────────────────────────

    def get_settings(self, project_id: str) -> dict[str, Any]:
        self.repo.ensure_policy_version()
        return self.repo.get_settings(project_id)

    def update_settings(self, project_id: str, **updates: Any) -> dict[str, Any]:
        self.repo.ensure_policy_version()
        return self.repo.update_settings(project_id, **updates)

    def archive_project(self, project_id: str) -> dict[str, Any]:
        return self.update_settings(project_id, archived=True, automatic_context_use=False)

    def restore_project(self, project_id: str) -> dict[str, Any]:
        return self.update_settings(project_id, archived=False, automatic_context_use=True)

    # ── Items ────────────────────────────────────────────────────────────────

    def create_item(
        self,
        *,
        project_id: str,
        category: str,
        title: str,
        safe_summary: str,
        scope_type: str = "project",
        workspace_id: str | None = None,
        repository_id: str | None = None,
        structured_value: dict[str, Any] | None = None,
        source_type: str = "manual",
        source_references: list[str] | None = None,
        priority: int | None = None,
        context_eligibility: str | None = None,
        verification_state: str = "user-approved",
        confidence: str = "medium",
        expires_at: str | None = None,
        workspace_root_revoked: bool = False,
        source_session_id: str | None = None,
        source_session_item_id: str | None = None,
        source_import_id: str | None = None,
        source_note: str = "",
    ) -> dict[str, Any]:
        self.repo.ensure_policy_version()
        settings = self.repo.get_settings(project_id)
        spec = get_category_spec(category)
        src = validate_source_type(source_type)
        clean_proj, clean_scope, clean_ws, clean_repo = validate_ownership(
            project_id=project_id,
            scope_type=scope_type,
            workspace_id=workspace_id,
            repository_id=repository_id,
            requires_workspace_or_repo=spec.requires_workspace_or_repo,
            project_archived=bool(settings.get("archived")),
            workspace_root_revoked=workspace_root_revoked,
            is_file_related=(spec.name in {"file-role", "directory-role"}),
        )
        clean_title, clean_summary, sv = validate_manual_payload(
            category=spec.name,
            title=title,
            safe_summary=safe_summary,
            structured_value=structured_value,
        )
        prio = validate_priority(priority if priority is not None else spec.default_priority)
        elig = validate_context_eligibility(context_eligibility, spec.name)

        item = self.repo.create_item(
            project_id=clean_proj,
            scope_type=clean_scope,
            workspace_id=clean_ws,
            repository_id=clean_repo,
            category=spec.name,
            title=clean_title,
            safe_summary=clean_summary,
            structured_value=sv,
            source_type=src,
            source_references=source_references or [],
            priority=prio,
            context_eligibility=elig,
            verification_state=verification_state,
            confidence=confidence,
            expires_at=expires_at,
            source_session_id=source_session_id,
            source_session_item_id=source_session_item_id,
            source_import_id=source_import_id,
            source_note=source_note,
        )
        self._detect_conflicts(item)
        logger.info('{"event": "project memory created", "project_id": "%s", "category": "%s"}', clean_proj, spec.name)
        return item

    def get_item(self, project_id: str, project_memory_id: str) -> dict[str, Any] | None:
        return self.repo.get_item(project_id, project_memory_id)

    def list_items(self, project_id: str, **filters: Any) -> list[dict[str, Any]]:
        return self.repo.list_items(project_id, **filters)

    def update_item(
        self,
        project_id: str,
        project_memory_id: str,
        *,
        expected_revision: int | None = None,
        change_reason: str = "user_edit",
        workspace_root_revoked: bool = False,
        **fields: Any,
    ) -> dict[str, Any]:
        cur = self.repo.get_item(project_id, project_memory_id)
        if cur is None:
            raise KeyError(f"Project memory '{project_memory_id}' not found in project '{project_id}'.")
        assert_immutable_ownership(
            cur,
            project_id=fields.get("project_id"),
            scope_type=fields.get("scope_type"),
            workspace_id=fields.get("workspace_id"),
            repository_id=fields.get("repository_id"),
        )
        if cur["category"] in {"file-role", "directory-role"} and workspace_root_revoked:
            from sovereign_backend.memory.project.ownership import OwnershipValidationError
            raise OwnershipValidationError("Revoked workspace roots block file-related memory updates.")

        new_title = fields.get("title", cur["title"])
        new_summary = fields.get("safe_summary", cur["safe_summary"])
        new_sv = fields.get("structured_value", cur["structured_value"])
        clean_title, clean_summary, sv = validate_manual_payload(
            category=cur["category"],
            title=str(new_title),
            safe_summary=str(new_summary),
            structured_value=new_sv if isinstance(new_sv, dict) else {},
        )
        prio = validate_priority(int(fields.get("priority", cur["priority"])))
        elig = validate_context_eligibility(fields.get("context_eligibility", cur["context_eligibility"]), cur["category"])
        updated = self.repo.update_item(
            project_id,
            project_memory_id,
            expected_revision=expected_revision,
            change_reason=change_reason,
            title=clean_title,
            safe_summary=clean_summary,
            structured_value=sv,
            priority=prio,
            context_eligibility=elig,
            verification_state=fields.get("verification_state", "user-edited"),
            confidence=fields.get("confidence", cur["confidence"]),
            staleness_state=fields.get("staleness_state", cur["staleness_state"]),
            status=fields.get("status", cur["status"]),
            expires_at=fields.get("expires_at", cur["expires_at"]),
        )
        self._detect_conflicts(updated)
        logger.info('{"event": "project memory revised", "project_id": "%s"}', project_id)
        return updated

    def delete_item(self, project_id: str, project_memory_id: str, *, expected_revision: int | None = None) -> dict[str, Any]:
        res = self.repo.update_item(
            project_id,
            project_memory_id,
            expected_revision=expected_revision,
            change_reason="user_delete",
            status="deleted",
        )
        logger.info('{"event": "project memory deleted", "project_id": "%s"}', project_id)
        return res

    # ── Session Promotions ───────────────────────────────────────────────────

    def create_promotion(
        self,
        *,
        project_id: str,
        session_id: str,
        session_memory_item_id: str,
        proposed_category: str,
        scope_type: str = "project",
        workspace_id: str | None = None,
        repository_id: str | None = None,
        proposed_title: str | None = None,
        proposed_summary: str | None = None,
    ) -> dict[str, Any]:
        settings = self.repo.get_settings(project_id)
        spec = get_category_spec(proposed_category)
        validate_ownership(
            project_id=project_id,
            scope_type=scope_type,
            workspace_id=workspace_id,
            repository_id=repository_id,
            requires_workspace_or_repo=spec.requires_workspace_or_repo,
            project_archived=bool(settings.get("archived")),
        )
        sess_item = validate_session_item_for_project(
            self.session_memory,
            project_id=project_id,
            session_id=session_id,
            session_memory_item_id=session_memory_item_id,
        )
        title = (proposed_title or sess_item["title"]).strip()
        summary = (proposed_summary or sess_item["safe_summary"]).strip()
        validate_manual_payload(category=spec.name, title=title, safe_summary=summary)
        return self.repo.create_promotion(
            project_id=project_id,
            scope_type=scope_type,
            workspace_id=workspace_id,
            repository_id=repository_id,
            source_session_id=session_id,
            source_session_item_id=session_memory_item_id,
            proposed_category=spec.name,
            proposed_title=title,
            proposed_summary=summary,
        )

    def list_promotions(self, project_id: str) -> list[dict[str, Any]]:
        return self.repo.list_promotions(project_id)

    def approve_promotion(self, project_id: str, promotion_id: str) -> dict[str, Any]:
        promo = self.repo.get_promotion(project_id, promotion_id)
        if promo is None:
            raise KeyError(f"Promotion '{promotion_id}' not found.")
        if promo["status"] != "pending":
            raise ValueError(f"Promotion is already '{promo['status']}'.")
        item = self.create_item(
            project_id=project_id,
            category=promo["proposed_category"],
            title=promo["proposed_title"],
            safe_summary=promo["proposed_summary"],
            scope_type=promo["scope_type"],
            workspace_id=promo["workspace_id"],
            repository_id=promo["repository_id"],
            source_type="session-promotion",
            source_session_id=promo["source_session_id"],
            source_session_item_id=promo["source_session_item_id"],
            source_note=f"Promoted from session {promo['source_session_id']}",
        )
        updated_promo = self.repo.update_promotion(
            project_id,
            promotion_id,
            status="approved",
            project_memory_id=item["project_memory_id"],
        )
        logger.info('{"event": "project memory promoted", "project_id": "%s"}', project_id)
        return {"promotion": updated_promo, "item": item}

    def reject_promotion(self, project_id: str, promotion_id: str, reason: str = "rejected_by_user") -> dict[str, Any]:
        promo = self.repo.get_promotion(project_id, promotion_id)
        if promo is None:
            raise KeyError(f"Promotion '{promotion_id}' not found.")
        return self.repo.update_promotion(project_id, promotion_id, status="rejected", rejection_reason=reason)

    # ── Architecture Decisions ───────────────────────────────────────────────

    def create_decision(self, *, project_id: str, **kwargs: Any) -> dict[str, Any]:
        settings = self.repo.get_settings(project_id)
        validate_ownership(
            project_id=project_id,
            scope_type=kwargs.get("scope_type", "project"),
            workspace_id=kwargs.get("workspace_id"),
            repository_id=kwargs.get("repository_id"),
            project_archived=bool(settings.get("archived")),
        )
        status = validate_adr_status(kwargs.get("status", "proposed"))
        validate_manual_payload(
            category="architecture-decision",
            title=kwargs["title"],
            safe_summary=kwargs["decision"],
        )
        adr = self.repo.create_decision(project_id=project_id, status=status, **{k: v for k, v in kwargs.items() if k != "status"})
        if status == "accepted":
            logger.info('{"event": "architecture decision accepted", "project_id": "%s"}', project_id)
        return adr

    def list_decisions(self, project_id: str, *, status: str | None = None) -> list[dict[str, Any]]:
        return self.repo.list_decisions(project_id, status=status)

    def update_decision(self, project_id: str, decision_id: str, **fields: Any) -> dict[str, Any]:
        cur = self.repo.get_decision(project_id, decision_id)
        if cur is None:
            raise KeyError(f"Decision '{decision_id}' not found.")
        new_status = validate_adr_status(fields.get("status", cur["status"])) if "status" in fields else cur["status"]
        assert_decision_mutable(cur["status"], new_status)
        if "title" in fields or "decision" in fields:
            validate_manual_payload(
                category="architecture-decision",
                title=fields.get("title", cur["title"]),
                safe_summary=fields.get("decision", cur["decision"]),
            )
        updated = self.repo.update_decision(project_id, decision_id, **{**fields, "status": new_status})
        if new_status == "accepted" and cur["status"] != "accepted":
            logger.info('{"event": "architecture decision accepted", "project_id": "%s"}', project_id)
        return updated

    def supersede_decision(self, project_id: str, old_decision_id: str, **new_fields: Any) -> dict[str, Any]:
        old = self.repo.get_decision(project_id, old_decision_id)
        if old is None:
            raise KeyError(f"Decision '{old_decision_id}' not found.")
        new_adr = self.create_decision(
            project_id=project_id,
            scope_type=new_fields.get("scope_type", old["scope_type"]),
            workspace_id=new_fields.get("workspace_id", old["workspace_id"]),
            repository_id=new_fields.get("repository_id", old["repository_id"]),
            title=new_fields["title"],
            context=new_fields.get("context", old["context"]),
            decision=new_fields["decision"],
            consequences=new_fields.get("consequences", ""),
            alternatives=new_fields.get("alternatives", []),
            related_artifacts=new_fields.get("related_artifacts", old["related_artifacts"]),
            related_repositories=new_fields.get("related_repositories", old["related_repositories"]),
            status=new_fields.get("status", "accepted"),
        )
        updated_old = self.repo.update_decision(
            project_id,
            old_decision_id,
            status="superseded",
            superseded_by=new_adr["decision_id"],
        )
        logger.info('{"event": "architecture decision superseded", "project_id": "%s"}', project_id)
        return {"superseded": updated_old, "replacement": new_adr}

    # ── Conflicts & Staleness ────────────────────────────────────────────────

    def _detect_conflicts(self, new_item: dict[str, Any]) -> list[dict[str, Any]]:
        if new_item.get("status") != "active":
            return []
        others = self.repo.list_items(new_item["project_id"], category=new_item["category"], status="active")
        existing = self.repo.list_conflicts(new_item["project_id"], resolution_state="open")
        pairs = {frozenset({c["memory_item_a_id"], c["memory_item_b_id"]}) for c in existing if c.get("memory_item_b_id")}
        created = []
        for other in others:
            if other["project_memory_id"] == new_item["project_memory_id"]:
                continue
            if other["scope_type"] != new_item["scope_type"] or other.get("workspace_id") != new_item.get("workspace_id"):
                continue
            if other["title"].strip().lower() == new_item["title"].strip().lower() and other["safe_summary"].strip().lower() != new_item["safe_summary"].strip().lower():
                pair = frozenset({other["project_memory_id"], new_item["project_memory_id"]})
                if pair not in pairs:
                    c = self.repo.create_conflict(
                        project_id=new_item["project_id"],
                        memory_item_a_id=other["project_memory_id"],
                        memory_item_b_id=new_item["project_memory_id"],
                        conflict_type=classify_project_conflict(new_item["category"]),
                        reason=f"Conflicting {new_item['category']} statements for '{new_item['title']}'.",
                    )
                    created.append(c)
                    logger.info('{"event": "project memory conflict detected", "project_id": "%s"}', new_item["project_id"])
        return created

    def list_conflicts(self, project_id: str, *, resolution_state: str | None = None) -> list[dict[str, Any]]:
        return self.repo.list_conflicts(project_id, resolution_state=resolution_state)

    def resolve_conflict(
        self,
        project_id: str,
        conflict_id: str,
        *,
        resolution_state: str,
        winning_memory_id: str | None = None,
        resolution_note: str = "",
    ) -> dict[str, Any]:
        c = self.repo.get_conflict(project_id, conflict_id)
        if c is None:
            raise KeyError(f"Conflict '{conflict_id}' not found.")
        if resolution_state == "resolved-keep-a" and c.get("memory_item_b_id"):
            winning_memory_id = c["memory_item_a_id"]
            self.repo.update_item(project_id, c["memory_item_b_id"], change_reason="conflict_superseded", status="superseded")
        elif resolution_state == "resolved-keep-b" and c.get("memory_item_b_id"):
            winning_memory_id = c["memory_item_b_id"]
            self.repo.update_item(project_id, c["memory_item_a_id"], change_reason="conflict_superseded", status="superseded")
        res = self.repo.resolve_conflict(
            project_id,
            conflict_id,
            resolution_state=resolution_state,
            winning_memory_id=winning_memory_id,
            resolution_note=resolution_note,
        )
        logger.info('{"event": "project memory conflict resolved", "project_id": "%s"}', project_id)
        return res

    def check_staleness(
        self,
        project_id: str,
        *,
        revoked_workspace_ids: list[str] | None = None,
        current_head_commit: str | None = None,
        existing_relative_paths: list[str] | None = None,
        available_command_profiles: list[str] | None = None,
        artifact_revisions: dict[str, int | str] | None = None,
        unavailable_artifact_ids: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        settings = self.repo.get_settings(project_id)
        items = self.repo.list_items(project_id, status="active")
        superseded_adrs = {d["decision_id"] for d in self.repo.list_decisions(project_id, status="superseded")}
        checks = []
        for item in items:
            prev = item["staleness_state"]
            new_state, reason = evaluate_item_staleness(
                item,
                project_archived=bool(settings.get("archived")),
                revoked_workspace_ids=set(revoked_workspace_ids or []),
                current_head_commit=current_head_commit,
                existing_relative_paths=set(existing_relative_paths) if existing_relative_paths is not None else None,
                available_command_profiles=set(available_command_profiles) if available_command_profiles is not None else None,
                artifact_revisions=artifact_revisions,
                unavailable_artifact_ids=set(unavailable_artifact_ids or []),
                superseded_decision_ids=superseded_adrs,
            )
            if new_state != prev:
                self.repo.update_item(
                    project_id,
                    item["project_memory_id"],
                    change_reason="staleness_check",
                    staleness_state=new_state,
                )
                ev = "project memory revalidated" if new_state == "current" else "project memory became stale"
                logger.info('{"event": "%s", "project_id": "%s"}', ev, project_id)
            chk = self.repo.record_staleness_check(
                project_id=project_id,
                project_memory_id=item["project_memory_id"],
                previous_state=prev,
                new_state=new_state,
                reason=reason,
                referenced_repo_rev=(item.get("structured_value") or {}).get("head_commit"),
                current_repo_rev=current_head_commit,
                referenced_artifact_rev=str((item.get("structured_value") or {}).get("artifact_revision")) if (item.get("structured_value") or {}).get("artifact_revision") is not None else None,
            )
            checks.append(chk)
        return checks

    # ── Context Preview & Use Records ────────────────────────────────────────

    def preview_context(
        self,
        *,
        project_id: str,
        context_window_tokens: int,
        workspace_id: str | None = None,
        repository_id: str | None = None,
        archived_workspace_ids: list[str] | None = None,
        task_categories: list[str] | None = None,
        include_manual_ids: list[str] | None = None,
        user_memory_tokens_used: int = 0,
        session_id: str | None = None,
        task_request_id: str | None = None,
        agent_id: str | None = None,
        skill_id: str | None = None,
        record_usage: bool = False,
    ) -> dict[str, Any]:
        settings = self.repo.get_settings(project_id)
        items = self.repo.list_items(project_id)
        open_confs = self.repo.list_conflicts(project_id, resolution_state="open")
        conf_ids = set()
        for c in open_confs:
            conf_ids.add(c["memory_item_a_id"])
            if c.get("memory_item_b_id"):
                conf_ids.add(c["memory_item_b_id"])

        plan = select_project_memories(
            items,
            settings=settings,
            open_conflict_item_ids=conf_ids,
            context_window_tokens=context_window_tokens,
            workspace_id=workspace_id,
            repository_id=repository_id,
            archived_workspace_ids=set(archived_workspace_ids or []),
            task_categories=set(task_categories or []) if task_categories else None,
            include_manual_ids=set(include_manual_ids or []),
            user_memory_tokens_used=user_memory_tokens_used,
        )
        accepted_adrs = self.repo.list_decisions(project_id, status="accepted")
        assembled = assemble_project_context_sections(
            selected_items=plan["selected"],
            accepted_decisions=accepted_adrs,
        )
        if record_usage:
            for sel in plan["selected"]:
                self.repo.record_use(
                    project_id=project_id,
                    project_memory_id=sel["project_memory_id"],
                    task_request_id=task_request_id,
                    session_id=session_id,
                    agent_id=agent_id,
                    skill_id=skill_id,
                    selection_reason=sel["selection_reason"],
                    staleness_state=sel["staleness_state"],
                    token_estimate=sel["token_estimate"],
                    included=True,
                )
            logger.info('{"event": "project memory used", "project_id": "%s"}', project_id)
        return {**plan, "assembly": assembled}

    def list_use_records(self, project_id: str, *, session_id: str | None = None) -> list[dict[str, Any]]:
        return self.repo.list_use_records(project_id, session_id=session_id)

    # ── Export & Import ──────────────────────────────────────────────────────

    def export_project_memory(self, project_id: str, *, export_format: str = "json") -> dict[str, Any]:
        items = self.repo.list_items(project_id)
        decisions = self.repo.list_decisions(project_id)
        conflicts = self.repo.list_conflicts(project_id)
        content, digest, item_count, dec_count = build_project_export(
            project_id=project_id,
            items=items,
            decisions=decisions,
            conflicts=conflicts,
            export_format=export_format,
        )
        rec = self.repo.record_export(
            project_id=project_id,
            export_format=export_format,
            item_count=item_count,
            decision_count=dec_count,
            content_digest=digest,
        )
        logger.info('{"event": "project memory exported", "project_id": "%s"}', project_id)
        return {"record": rec, "content": content}

    def preview_import(
        self,
        project_id: str,
        *,
        content: str,
        import_format: str = "json",
        workspace_map: dict[str, str] | None = None,
        repository_map: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        existing = self.repo.list_items(project_id)
        return evaluate_project_import(
            target_project_id=project_id,
            content=content,
            import_format=import_format,
            existing_items=existing,
            workspace_map=workspace_map,
            repository_map=repository_map,
        )

    def apply_import(
        self,
        project_id: str,
        *,
        content: str,
        import_format: str = "json",
        workspace_map: dict[str, str] | None = None,
        repository_map: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        preview = self.preview_import(
            project_id,
            content=content,
            import_format=import_format,
            workspace_map=workspace_map,
            repository_map=repository_map,
        )
        created = []
        for cand in preview["accepted"]:
            created.append(
                self.create_item(
                    project_id=project_id,
                    category=cand["category"],
                    title=cand["title"],
                    safe_summary=cand["safe_summary"],
                    scope_type=cand["scope_type"],
                    workspace_id=cand["workspace_id"],
                    repository_id=cand["repository_id"],
                    structured_value=cand["structured_value"],
                    source_type="approved-import",
                    priority=cand["priority"],
                    context_eligibility=cand["context_eligibility"],
                    verification_state="imported",
                    source_note=f"Imported (digest {preview['content_digest'][:12]})",
                )
            )
        rec = self.repo.record_import(
            project_id=project_id,
            import_format=import_format,
            total_candidates=preview["total_candidates"],
            imported_count=len(created),
            skipped_count=len(preview["skipped"]),
            blocked_count=len(preview["blocked"]),
            content_digest=preview["content_digest"],
        )
        logger.info('{"event": "project memory imported", "project_id": "%s"}', project_id)
        return {"record": rec, "imported_items": created, "preview": preview}
