"""
Service layer for Step 59: User Profile and Long-Term Memory.
Enforces user-controlled creation, session promotion, conflict resolution,
budgeted cross-session selection, use-record transparency, export, and import.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.memory.long_term.categories import (
    validate_category,
    validate_confidence,
    validate_context_eligibility,
    validate_priority,
    validate_scope,
    validate_source_type,
    validate_verification_state,
)
from sovereign_backend.memory.long_term.export import build_sanitized_export
from sovereign_backend.memory.long_term.importer import evaluate_import_candidates
from sovereign_backend.memory.long_term.models import (
    DEFAULT_PRIORITY,
    compute_expires_at,
)
from sovereign_backend.memory.long_term.repository import LongTermMemoryRepository
from sovereign_backend.memory.long_term.selection import select_long_term_memories
from sovereign_backend.memory.long_term.sensitivity import (
    LongTermMemorySensitivityError,
    scan_long_term_memory_text,
)
from sovereign_backend.memory.service import SessionMemoryService


class PromotionEligibilityError(ValueError):
    """Raised when a Step 58 session memory item is not eligible for promotion."""


class LongTermMemoryService:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.repo = LongTermMemoryRepository(self.db_path)
        self.session_memory = SessionMemoryService(self.db_path)

    # ── Settings ─────────────────────────────────────────────────────────────

    def get_settings(self, user_profile_id: str) -> dict[str, Any]:
        self.repo.ensure_policy_version()
        return self.repo.get_settings(user_profile_id)

    def update_settings(self, user_profile_id: str, **updates: Any) -> dict[str, Any]:
        self.repo.ensure_policy_version()
        return self.repo.update_settings(user_profile_id, **updates)

    # ── CRUD & Revisions ─────────────────────────────────────────────────────

    def create_item(
        self,
        *,
        user_profile_id: str,
        category: str,
        title: str,
        statement: str,
        scope: str = "global",
        scope_target: str | None = None,
        structured_value: dict[str, Any] | None = None,
        source_type: str = "manual",
        confidence: str = "medium",
        verification_state: str = "user-approved",
        sensitivity_category: str | None = None,
        context_eligibility: str | None = None,
        priority: int = DEFAULT_PRIORITY,
        expiration_policy: str = "never",
        custom_expires_at: str | None = None,
        source_session_id: str | None = None,
        source_session_item_id: str | None = None,
        source_import_id: str | None = None,
        source_note: str = "",
    ) -> dict[str, Any]:
        self.repo.ensure_policy_version()
        clean_title = (title or "").strip()
        clean_statement = (statement or "").strip()
        if not clean_title or not clean_statement:
            raise ValueError("title and statement must be non-empty.")

        cat = validate_category(category)
        clean_scope, clean_target = validate_scope(scope, scope_target)
        src = validate_source_type(source_type)
        conf = validate_confidence(confidence)
        ver = validate_verification_state(verification_state)
        prio = validate_priority(priority)
        sens, elig = scan_long_term_memory_text(
            clean_title,
            clean_statement,
            requested_sensitivity=sensitivity_category,
            requested_eligibility=context_eligibility,
        )
        elig = validate_context_eligibility(elig)
        expires_at = compute_expires_at(expiration_policy, custom_expires_at)

        item = self.repo.create_item(
            user_profile_id=user_profile_id,
            category=cat,
            scope=clean_scope,
            scope_target=clean_target,
            title=clean_title,
            statement=clean_statement,
            structured_value=structured_value or {},
            source_type=src,
            confidence=conf,
            verification_state=ver,
            sensitivity_category=sens,
            context_eligibility=elig,
            priority=prio,
            expiration_policy=expiration_policy,
            expires_at=expires_at,
            source_session_id=source_session_id,
            source_session_item_id=source_session_item_id,
            source_import_id=source_import_id,
            source_note=source_note,
        )
        self._detect_conflicts_for_item(item)
        return item

    def get_item(self, long_term_memory_id: str) -> dict[str, Any] | None:
        return self.repo.get_item(long_term_memory_id)

    def list_items(
        self,
        user_profile_id: str,
        *,
        category: str | None = None,
        status: str | None = None,
        scope: str | None = None,
        search: str | None = None,
        include_deleted: bool = False,
    ) -> list[dict[str, Any]]:
        self.expire_due_items(user_profile_id)
        return self.repo.list_items(
            user_profile_id,
            category=category,
            status=status,
            scope=scope,
            search=search,
            include_deleted=include_deleted,
        )

    def update_item(
        self,
        long_term_memory_id: str,
        *,
        expected_revision: int | None = None,
        change_reason: str = "user_edit",
        **fields: Any,
    ) -> dict[str, Any]:
        current = self.repo.get_item(long_term_memory_id)
        if current is None:
            raise KeyError(f"Long-term memory '{long_term_memory_id}' not found.")

        new_title = str(fields.get("title", current["title"])).strip()
        new_statement = str(fields.get("statement", current["statement"])).strip()
        if not new_title or not new_statement:
            raise ValueError("title and statement must be non-empty.")

        new_scope, new_target = validate_scope(
            str(fields.get("scope", current["scope"])),
            fields.get("scope_target", current["scope_target"]),
        )
        new_conf = validate_confidence(str(fields.get("confidence", current["confidence"])))
        new_ver = validate_verification_state(
            str(fields.get("verification_state", "user-edited"))
        )
        new_prio = validate_priority(int(fields.get("priority", current["priority"])))
        sens, elig = scan_long_term_memory_text(
            new_title,
            new_statement,
            requested_sensitivity=fields.get("sensitivity_category", current["sensitivity_category"]),
            requested_eligibility=fields.get("context_eligibility", current["context_eligibility"]),
        )
        elig = validate_context_eligibility(elig)

        exp_policy = str(fields.get("expiration_policy", current["expiration_policy"]))
        if "expiration_policy" in fields or "custom_expires_at" in fields:
            expires_at = compute_expires_at(exp_policy, fields.get("custom_expires_at"))
        else:
            expires_at = current["expires_at"]

        updated = self.repo.update_item(
            long_term_memory_id,
            expected_revision=expected_revision,
            change_reason=change_reason,
            title=new_title,
            statement=new_statement,
            structured_value=fields.get("structured_value", current["structured_value"]),
            scope=new_scope,
            scope_target=new_target,
            confidence=new_conf,
            verification_state=new_ver,
            sensitivity_category=sens,
            context_eligibility=elig,
            priority=new_prio,
            expiration_policy=exp_policy,
            expires_at=expires_at,
        )
        self._detect_conflicts_for_item(updated)
        return updated

    def archive_item(self, long_term_memory_id: str, expected_revision: int | None = None) -> dict[str, Any]:
        return self.repo.update_item(
            long_term_memory_id,
            expected_revision=expected_revision,
            change_reason="user_archive",
            status="archived",
        )

    def restore_item(self, long_term_memory_id: str, expected_revision: int | None = None) -> dict[str, Any]:
        return self.repo.update_item(
            long_term_memory_id,
            expected_revision=expected_revision,
            change_reason="user_restore",
            status="active",
        )

    def delete_item(self, long_term_memory_id: str, expected_revision: int | None = None) -> dict[str, Any]:
        return self.repo.update_item(
            long_term_memory_id,
            expected_revision=expected_revision,
            change_reason="user_delete",
            status="deleted",
        )

    def delete_all(self, user_profile_id: str) -> dict[str, Any]:
        deleted_count = self.repo.delete_all_for_profile(user_profile_id)
        return {"user_profile_id": user_profile_id, "deleted_count": deleted_count}

    def list_revisions(self, long_term_memory_id: str) -> list[dict[str, Any]]:
        return self.repo.list_revisions(long_term_memory_id)

    def list_sources(self, long_term_memory_id: str) -> list[dict[str, Any]]:
        return self.repo.list_sources(long_term_memory_id)

    def expire_due_items(self, user_profile_id: str, *, now: datetime | None = None) -> int:
        current = now or datetime.now(timezone.utc)
        items = self.repo.list_items(user_profile_id, status="active")
        expired_count = 0
        for item in items:
            exp = item.get("expires_at")
            if not exp:
                continue
            parsed = datetime.fromisoformat(exp.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            if parsed <= current:
                self.repo.update_item(
                    item["long_term_memory_id"],
                    change_reason="expired",
                    status="expired",
                )
                expired_count += 1
        return expired_count

    # ── Session Promotion ────────────────────────────────────────────────────

    def promote_from_session(
        self,
        *,
        user_profile_id: str,
        session_id: str,
        session_memory_item_id: str,
        category: str,
        scope: str = "global",
        scope_target: str | None = None,
        title: str | None = None,
        statement: str | None = None,
        context_eligibility: str | None = None,
        priority: int = DEFAULT_PRIORITY,
        expiration_policy: str = "never",
        custom_expires_at: str | None = None,
        approve: bool = True,
        rejection_reason: str | None = None,
    ) -> dict[str, Any]:
        sess_item = self.session_memory.repo.get_item(session_id, session_memory_item_id)
        if sess_item is None:
            raise PromotionEligibilityError(
                f"Session memory item '{session_memory_item_id}' not found in session '{session_id}'."
            )
        if sess_item.get("status") != "approved":
            raise PromotionEligibilityError(
                f"Only approved session memories may be promoted (current status: '{sess_item.get('status')}')."
            )
        if sess_item.get("expires_at"):
            parsed = datetime.fromisoformat(sess_item["expires_at"].replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            if parsed <= datetime.now(timezone.utc):
                raise PromotionEligibilityError("Expired session memory cannot be promoted.")

        open_session_conflicts = [
            c
            for c in self.session_memory.repo.list_conflicts(session_id)
            if c.get("resolution_state") == "open"
        ]
        for conf in open_session_conflicts:
            if session_memory_item_id in {conf.get("memory_item_a_id"), conf.get("memory_item_b_id")}:
                raise PromotionEligibilityError(
                    "Session memory item has an unresolved contradiction and cannot be promoted."
                )

        final_title = (title or sess_item["title"]).strip()
        final_statement = (statement or sess_item["safe_summary"]).strip()
        cat = validate_category(category)
        clean_scope, clean_target = validate_scope(scope, scope_target)
        sens, elig = scan_long_term_memory_text(
            final_title,
            final_statement,
            requested_sensitivity=sess_item.get("sensitivity_category"),
            requested_eligibility=context_eligibility,
        )

        if not approve:
            promo = self.repo.create_promotion(
                user_profile_id=user_profile_id,
                source_session_id=session_id,
                source_session_item_id=session_memory_item_id,
                long_term_memory_id=None,
                status="rejected",
                proposed_category=cat,
                proposed_scope=clean_scope,
                proposed_scope_target=clean_target,
                proposed_title=final_title,
                proposed_statement=final_statement,
                sensitivity_category=sens,
                rejection_reason=rejection_reason or "rejected_by_user",
            )
            return {"promotion": promo, "item": None}

        item = self.create_item(
            user_profile_id=user_profile_id,
            category=cat,
            title=final_title,
            statement=final_statement,
            scope=clean_scope,
            scope_target=clean_target,
            structured_value=sess_item.get("structured_value", {}),
            source_type="session-promotion",
            confidence=sess_item.get("confidence", "medium"),
            verification_state="user-approved",
            sensitivity_category=sens,
            context_eligibility=elig,
            priority=priority,
            expiration_policy=expiration_policy,
            custom_expires_at=custom_expires_at,
            source_session_id=session_id,
            source_session_item_id=session_memory_item_id,
            source_note=f"Promoted from session {session_id}",
        )
        promo = self.repo.create_promotion(
            user_profile_id=user_profile_id,
            source_session_id=session_id,
            source_session_item_id=session_memory_item_id,
            long_term_memory_id=item["long_term_memory_id"],
            status="approved",
            proposed_category=cat,
            proposed_scope=clean_scope,
            proposed_scope_target=clean_target,
            proposed_title=final_title,
            proposed_statement=final_statement,
            sensitivity_category=sens,
        )
        return {"promotion": promo, "item": item}

    def list_promotions(self, user_profile_id: str) -> list[dict[str, Any]]:
        return self.repo.list_promotions(user_profile_id)

    # ── Conflicts ────────────────────────────────────────────────────────────

    def _detect_conflicts_for_item(self, new_item: dict[str, Any]) -> list[dict[str, Any]]:
        if new_item.get("status") != "active":
            return []
        others = self.repo.list_items(
            new_item["user_profile_id"],
            category=new_item["category"],
            status="active",
        )
        existing_conflicts = self.repo.list_conflicts(new_item["user_profile_id"], resolution_state="open")
        existing_pairs = {
            frozenset({c["memory_item_a_id"], c["memory_item_b_id"]})
            for c in existing_conflicts
        }
        created: list[dict[str, Any]] = []
        for other in others:
            if other["long_term_memory_id"] == new_item["long_term_memory_id"]:
                continue
            if other["scope"] != new_item["scope"] or other.get("scope_target") != new_item.get("scope_target"):
                continue
            same_title = other["title"].strip().lower() == new_item["title"].strip().lower()
            diff_stmt = other["statement"].strip().lower() != new_item["statement"].strip().lower()
            if same_title and diff_stmt:
                pair = frozenset({other["long_term_memory_id"], new_item["long_term_memory_id"]})
                if pair not in existing_pairs:
                    c = self.repo.create_conflict(
                        user_profile_id=new_item["user_profile_id"],
                        memory_item_a_id=other["long_term_memory_id"],
                        memory_item_b_id=new_item["long_term_memory_id"],
                        conflict_type="contradictory-statement",
                        reason=f"Conflicting statements for '{new_item['title']}' in category '{new_item['category']}'.",
                    )
                    created.append(c)
        return created

    def list_conflicts(self, user_profile_id: str, *, resolution_state: str | None = None) -> list[dict[str, Any]]:
        return self.repo.list_conflicts(user_profile_id, resolution_state=resolution_state)

    def resolve_conflict(
        self,
        conflict_id: str,
        *,
        resolution_state: str,
        winning_memory_id: str | None = None,
        resolution_note: str = "",
    ) -> dict[str, Any]:
        conflict = self.repo.get_conflict(conflict_id)
        if conflict is None:
            raise KeyError(f"Conflict '{conflict_id}' not found.")
        if resolution_state not in {"resolved-keep-a", "resolved-keep-b", "resolved-keep-both", "dismissed"}:
            raise ValueError(f"Unsupported resolution_state '{resolution_state}'.")

        if resolution_state == "resolved-keep-a":
            winning_memory_id = conflict["memory_item_a_id"]
            self.repo.update_item(
                conflict["memory_item_b_id"],
                change_reason="superseded_by_conflict_resolution",
                status="superseded",
            )
        elif resolution_state == "resolved-keep-b":
            winning_memory_id = conflict["memory_item_b_id"]
            self.repo.update_item(
                conflict["memory_item_a_id"],
                change_reason="superseded_by_conflict_resolution",
                status="superseded",
            )

        return self.repo.resolve_conflict(
            conflict_id,
            resolution_state=resolution_state,
            winning_memory_id=winning_memory_id,
            resolution_note=resolution_note,
        )

    # ── Context Selection & Use Records ──────────────────────────────────────

    def select_context(
        self,
        *,
        user_profile_id: str,
        session_id: str,
        context_window_tokens: int,
        execution_id: str | None = None,
        budget_ratio: float | None = None,
        domain: str | None = None,
        agent_id: str | None = None,
        tool_category: str | None = None,
        include_manual_ids: list[str] | None = None,
        record_usage: bool = True,
    ) -> dict[str, Any]:
        self.expire_due_items(user_profile_id)
        settings = self.get_settings(user_profile_id)
        items = self.repo.list_items(user_profile_id)
        open_conflicts = self.repo.list_conflicts(user_profile_id, resolution_state="open")
        conflict_ids: set[str] = set()
        for c in open_conflicts:
            conflict_ids.add(c["memory_item_a_id"])
            conflict_ids.add(c["memory_item_b_id"])

        plan = select_long_term_memories(
            items,
            settings=settings,
            open_conflict_item_ids=conflict_ids,
            context_window_tokens=context_window_tokens,
            budget_ratio=budget_ratio,
            domain=domain,
            agent_id=agent_id,
            tool_category=tool_category,
            include_manual_ids=set(include_manual_ids or []),
        )

        if record_usage:
            for sel in plan["selected"]:
                self.repo.record_use(
                    user_profile_id=user_profile_id,
                    session_id=session_id,
                    execution_id=execution_id,
                    long_term_memory_id=sel["long_term_memory_id"],
                    memory_revision=int(sel["revision"]),
                    selection_reason=sel["selection_reason"],
                    estimated_tokens=int(sel["estimated_tokens"]),
                    included=True,
                )
        return plan

    def list_use_records(
        self,
        *,
        user_profile_id: str | None = None,
        session_id: str | None = None,
    ) -> list[dict[str, Any]]:
        return self.repo.list_use_records(user_profile_id=user_profile_id, session_id=session_id)

    # ── Export & Import ──────────────────────────────────────────────────────

    def export_memories(self, user_profile_id: str, *, export_format: str = "json") -> dict[str, Any]:
        self.expire_due_items(user_profile_id)
        items = self.repo.list_items(user_profile_id)
        content, digest, count = build_sanitized_export(
            user_profile_id=user_profile_id,
            items=items,
            export_format=export_format,
        )
        record = self.repo.record_export(
            user_profile_id=user_profile_id,
            export_format=export_format,
            item_count=count,
            content_digest=digest,
        )
        return {"record": record, "content": content}

    def preview_import(self, user_profile_id: str, *, content: str, import_format: str = "json") -> dict[str, Any]:
        existing = self.repo.list_items(user_profile_id)
        return evaluate_import_candidates(
            content=content,
            import_format=import_format,
            existing_items=existing,
        )

    def commit_import(self, user_profile_id: str, *, content: str, import_format: str = "json") -> dict[str, Any]:
        preview = self.preview_import(user_profile_id, content=content, import_format=import_format)
        created_items: list[dict[str, Any]] = []
        for cand in preview["accepted"]:
            item = self.create_item(
                user_profile_id=user_profile_id,
                category=cand["category"],
                title=cand["title"],
                statement=cand["statement"],
                scope=cand["scope"],
                scope_target=cand["scope_target"],
                structured_value=cand["structured_value"],
                source_type="import",
                confidence=cand["confidence"],
                verification_state="imported",
                sensitivity_category=cand["sensitivity_category"],
                context_eligibility=cand["context_eligibility"],
                priority=cand["priority"],
                expiration_policy=cand["expiration_policy"],
                custom_expires_at=cand["expires_at"],
                source_note=f"Imported (digest {preview['content_digest'][:12]})",
            )
            created_items.append(item)

        record = self.repo.record_import(
            user_profile_id=user_profile_id,
            import_format=import_format,
            total_candidates=preview["total_candidates"],
            imported_count=len(created_items),
            skipped_count=len(preview["skipped"]),
            blocked_count=len(preview["blocked"]),
            content_digest=preview["content_digest"],
        )
        return {"record": record, "imported_items": created_items, "preview": preview}
