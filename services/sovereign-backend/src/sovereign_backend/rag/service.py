"""
Service layer for Step 63: RAG Context Assembly, Citations, and Memory Controls.
"""
from __future__ import annotations

import hashlib
import logging
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.knowledge.repository import KnowledgeRepository
from sovereign_backend.rag.cancellation import RagCancelledError
from sovereign_backend.rag.citation_validation import validate_claims_and_citations
from sovereign_backend.rag.citations import assign_run_citations
from sovereign_backend.rag.context_packing import pack_rag_context
from sovereign_backend.rag.evidence import build_evidence_block
from sovereign_backend.rag.export import build_rag_evidence_export
from sovereign_backend.rag.grounded_generation import generate_grounded_answer
from sovereign_backend.rag.memory_selection import select_rag_memories
from sovereign_backend.rag.models import (
    DEFAULT_DISTINCT_SOURCES,
    DEFAULT_EVIDENCE_BLOCKS,
    DEFAULT_RETRIEVED_CHUNKS,
    TERMINAL_RAG_STATES,
)
from sovereign_backend.rag.policy import RagPolicyError, validate_rag_request_bounds
from sovereign_backend.rag.prompt_contract import build_isolated_rag_prompt
from sovereign_backend.rag.query_construction import construct_safe_retrieval_query
from sovereign_backend.rag.query_rewriting import rewrite_query_locally
from sovereign_backend.rag.recovery import recover_interrupted_rag_runs
from sovereign_backend.rag.repository import RagRepository
from sovereign_backend.rag.retrieval_orchestrator import orchestrate_rag_retrieval
from sovereign_backend.rag.source_selection import resolve_authorized_collections
from sovereign_backend.rag.state_machine import validate_rag_transition
from sovereign_backend.rag.transfer_preview import build_external_transfer_preview
from sovereign_backend.rag.unsupported_claims import apply_unsupported_claim_policy
from sovereign_backend.retrieval.service import RetrievalService

logger = logging.getLogger(__name__)


class RagService:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self.repo = RagRepository(self.db_path)
        self.knowledge_repo = KnowledgeRepository(self.db_path)
        self.retrieval_svc = RetrievalService(self.db_path)

    def recover_on_startup(self) -> int:
        return recover_interrupted_rag_runs(self.repo)

    def get_settings(self) -> dict[str, Any]:
        return self.repo.get_settings()

    def update_settings(self, **updates: Any) -> dict[str, Any]:
        return self.repo.update_settings(**updates)

    def _assemble_context(
        self,
        *,
        rag_run_id: str,
        rag_mode: str,
        user_query: str,
        session_id: str | None,
        project_id: str | None,
        workspace_id: str | None,
        selected_collection_ids: list[str],
        blocked_collection_ids: list[str],
        selected_source_ids: list[str],
        blocked_source_ids: list[str],
        retrieval_mode: str,
        top_k: int,
        maximum_sources: int,
        maximum_evidence_blocks: int,
        require_current_only: bool,
        disable_memory: bool,
        include_session_memory: bool,
        include_long_term_memory: bool,
        include_project_memory: bool,
        selected_memory_ids: list[str],
        excluded_memory_ids: list[str],
        context_window_tokens: int,
    ) -> dict[str, Any]:
        settings = self.get_settings()
        safe_q = construct_safe_retrieval_query(user_query=user_query)
        rewrite = rewrite_query_locally(safe_q, enabled=settings["allow_query_rewriting"])
        memories = select_rag_memories(
            db_path=str(self.db_path),
            session_id=session_id,
            project_id=project_id,
            workspace_id=workspace_id,
            disable_memory=disable_memory,
            include_session_memory=include_session_memory,
            include_long_term_memory=include_long_term_memory,
            include_project_memory=include_project_memory,
            selected_memory_ids=selected_memory_ids,
            excluded_memory_ids=excluded_memory_ids,
            context_window_tokens=context_window_tokens,
        )
        auth_cols = resolve_authorized_collections(
            self.knowledge_repo,
            rag_mode=rag_mode,
            project_id=project_id,
            workspace_id=workspace_id,
            selected_collection_ids=selected_collection_ids,
            blocked_collection_ids=set(blocked_collection_ids),
        )
        ret = orchestrate_rag_retrieval(
            self.retrieval_svc,
            query=safe_q,
            collection_ids=auth_cols,
            retrieval_mode=retrieval_mode,
            project_id=project_id,
            workspace_id=workspace_id,
            selected_source_ids=selected_source_ids,
            blocked_source_ids=set(blocked_source_ids),
            require_current_only=require_current_only,
            top_k=top_k,
            maximum_sources=maximum_sources,
            maximum_evidence_blocks=maximum_evidence_blocks,
        )

        source_statuses: dict[str, str] = {}
        active_revs: dict[str, str] = {}
        for cid in auth_cols:
            for src in self.knowledge_repo.list_sources(cid):
                source_statuses[src["source_id"]] = src["status"]
                if src.get("status") == "ingested" and src.get("active_revision_id"):
                    active_revs[src["source_id"]] = src["active_revision_id"]

        evidence_blocks: list[dict[str, Any]] = []
        for cand in ret["selected"]:
            evidence_blocks.append(
                build_evidence_block(
                    rag_run_id=rag_run_id,
                    candidate=cand,
                    source_status=source_statuses.get(cand["source_id"], "missing"),
                    included=True,
                )
            )
        for exc in ret["excluded"]:
            if exc.get("injection_state") == "blocked":
                logger.info('{"event": "prompt injection detected", "rag_run_id": "%s"}', rag_run_id)
            evidence_blocks.append(
                build_evidence_block(
                    rag_run_id=rag_run_id,
                    candidate=exc,
                    source_status=source_statuses.get(exc["source_id"], "missing"),
                    included=False,
                    exclusion_reason=exc.get("exclusion_reason"),
                )
            )

        citations = assign_run_citations(rag_run_id=rag_run_id, evidence_blocks=evidence_blocks)
        packed = pack_rag_context(
            rag_run_id=rag_run_id,
            user_query=safe_q,
            memories=memories,
            evidence_blocks=evidence_blocks,
            citations=citations,
            context_window_tokens=context_window_tokens,
            evidence_budget_ratio=settings["max_evidence_budget_ratio"],
        )
        return {
            "rewrite": rewrite,
            "memories": memories,
            "authorized_collections": auth_cols,
            "active_source_revisions": active_revs,
            "evidence_blocks": evidence_blocks,
            "citations": citations,
            "packed": packed,
            "warnings": ret["warnings"],
        }

    def preview_context(
        self,
        *,
        user_query: str,
        rag_mode: str = "manual",
        retrieval_mode: str = "hybrid",
        session_id: str | None = None,
        project_id: str | None = None,
        workspace_id: str | None = None,
        selected_collection_ids: list[str] | None = None,
        blocked_collection_ids: list[str] | None = None,
        selected_source_ids: list[str] | None = None,
        blocked_source_ids: list[str] | None = None,
        require_current_only: bool = False,
        disable_memory: bool = False,
        include_session_memory: bool = True,
        include_long_term_memory: bool = True,
        include_project_memory: bool = True,
        selected_memory_ids: list[str] | None = None,
        excluded_memory_ids: list[str] | None = None,
        top_k: int = DEFAULT_RETRIEVED_CHUNKS,
        maximum_sources: int = DEFAULT_DISTINCT_SOURCES,
        maximum_evidence_blocks: int = DEFAULT_EVIDENCE_BLOCKS,
        context_window_tokens: int = 4096,
    ) -> dict[str, Any]:
        mode, q, k, max_src, max_ev = validate_rag_request_bounds(
            rag_mode=rag_mode,
            user_query=user_query,
            selected_collection_ids=selected_collection_ids or [],
            selected_source_ids=selected_source_ids or [],
            top_k=top_k,
            maximum_sources=maximum_sources,
            maximum_evidence_blocks=maximum_evidence_blocks,
            target_kind="local",
            allow_external_transfer=False,
        )
        preview_id = f"ragprev_{uuid.uuid4().hex[:12]}"
        assembled = self._assemble_context(
            rag_run_id=preview_id,
            rag_mode=mode,
            user_query=q,
            session_id=session_id,
            project_id=project_id,
            workspace_id=workspace_id,
            selected_collection_ids=selected_collection_ids or [],
            blocked_collection_ids=blocked_collection_ids or [],
            selected_source_ids=selected_source_ids or [],
            blocked_source_ids=blocked_source_ids or [],
            retrieval_mode=retrieval_mode,
            top_k=k,
            maximum_sources=max_src,
            maximum_evidence_blocks=max_ev,
            require_current_only=require_current_only,
            disable_memory=disable_memory,
            include_session_memory=include_session_memory,
            include_long_term_memory=include_long_term_memory,
            include_project_memory=include_project_memory,
            selected_memory_ids=selected_memory_ids or [],
            excluded_memory_ids=excluded_memory_ids or [],
            context_window_tokens=context_window_tokens,
        )
        return {
            "preview_id": preview_id,
            "budgets": assembled["packed"]["budgets"],
            "total_estimated_tokens": assembled["packed"]["total_estimated_tokens"],
            "memories": assembled["memories"],
            "evidence_blocks": assembled["evidence_blocks"],
            "citations": assembled["citations"],
            "context_blocks": assembled["packed"]["blocks"],
            "warnings": assembled["warnings"],
        }

    def create_run(
        self,
        *,
        user_query: str,
        rag_mode: str = "manual",
        retrieval_mode: str = "hybrid",
        session_id: str | None = None,
        task_request_id: str | None = None,
        project_id: str | None = None,
        workspace_id: str | None = None,
        selected_collection_ids: list[str] | None = None,
        blocked_collection_ids: list[str] | None = None,
        selected_source_ids: list[str] | None = None,
        blocked_source_ids: list[str] | None = None,
        require_current_only: bool = False,
        disable_memory: bool = False,
        include_session_memory: bool = True,
        include_long_term_memory: bool = True,
        include_project_memory: bool = True,
        selected_memory_ids: list[str] | None = None,
        excluded_memory_ids: list[str] | None = None,
        top_k: int = DEFAULT_RETRIEVED_CHUNKS,
        maximum_sources: int = DEFAULT_DISTINCT_SOURCES,
        maximum_evidence_blocks: int = DEFAULT_EVIDENCE_BLOCKS,
        context_window_tokens: int = 4096,
        target_kind: str = "local",
        target_id: str = "local-grounded",
        allow_external_transfer: bool = False,
        simulate_cancel: bool = False,
        override_answer: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        t0 = time.perf_counter()
        mode, q, k, max_src, max_ev = validate_rag_request_bounds(
            rag_mode=rag_mode,
            user_query=user_query,
            selected_collection_ids=selected_collection_ids or [],
            selected_source_ids=selected_source_ids or [],
            top_k=top_k,
            maximum_sources=maximum_sources,
            maximum_evidence_blocks=maximum_evidence_blocks,
            target_kind=target_kind,
            allow_external_transfer=allow_external_transfer,
        )
        run = self.repo.create_run(
            session_id=session_id,
            task_request_id=task_request_id,
            project_id=project_id,
            workspace_id=workspace_id,
            rag_mode=mode,
            retrieval_mode=retrieval_mode,
            collection_count=len(selected_collection_ids or []),
            source_count=len(selected_source_ids or []),
            target_kind=target_kind,
            target_id=target_id,
        )
        rid = run["rag_run_id"]
        logger.info('{"event": "RAG run created", "rag_run_id": "%s"}', rid)

        try:
            validate_rag_transition(run["state"], "validating")
            run = self.repo.update_run(rid, state="validating", event_message="Validating request")

            if simulate_cancel:
                raise RagCancelledError("Cancelled during validation.")

            validate_rag_transition(run["state"], "retrieving")
            run = self.repo.update_run(rid, state="retrieving", event_message="Running retrieval")
            logger.info('{"event": "retrieval started", "rag_run_id": "%s"}', rid)

            assembled = self._assemble_context(
                rag_run_id=rid,
                rag_mode=mode,
                user_query=q,
                session_id=session_id,
                project_id=project_id,
                workspace_id=workspace_id,
                selected_collection_ids=selected_collection_ids or [],
                blocked_collection_ids=blocked_collection_ids or [],
                selected_source_ids=selected_source_ids or [],
                blocked_source_ids=blocked_source_ids or [],
                retrieval_mode=retrieval_mode,
                top_k=k,
                maximum_sources=max_src,
                maximum_evidence_blocks=max_ev,
                require_current_only=require_current_only,
                disable_memory=disable_memory,
                include_session_memory=include_session_memory,
                include_long_term_memory=include_long_term_memory,
                include_project_memory=include_project_memory,
                selected_memory_ids=selected_memory_ids or [],
                excluded_memory_ids=excluded_memory_ids or [],
                context_window_tokens=context_window_tokens,
            )
            logger.info('{"event": "retrieval completed", "rag_run_id": "%s"}', rid)

            validate_rag_transition(run["state"], "filtering")
            run = self.repo.update_run(rid, state="filtering", event_message="Filtering evidence")
            validate_rag_transition(run["state"], "packing")
            run = self.repo.update_run(rid, state="packing", event_message="Packing isolated context")

            self.repo.persist_context_and_evidence(
                rag_run_id=rid,
                blocks=assembled["packed"]["blocks"],
                evidence_blocks=assembled["evidence_blocks"],
                memories=assembled["memories"],
            )
            logger.info('{"event": "context packed", "rag_run_id": "%s"}', rid)

            # External transfer requires preview + explicit approval before generation
            if target_kind == "external":
                preview = build_external_transfer_preview(
                    rag_run_id=rid,
                    provider=target_id.split(":")[0] if ":" in target_id else "external",
                    model=target_id,
                    packed_evidence=assembled["packed"]["packed_evidence"],
                    memories=assembled["memories"],
                    total_tokens=assembled["packed"]["total_estimated_tokens"],
                )
                saved_preview = self.repo.create_transfer_preview(preview)
                validate_rag_transition(run["state"], "awaiting-external-approval")
                run = self.repo.update_run(
                    rid,
                    state="awaiting-external-approval",
                    evidence_count=len(assembled["packed"]["packed_evidence"]),
                    memory_count=len(assembled["memories"]),
                    event_message="Awaiting external transfer approval",
                )
                logger.info('{"event": "external transfer preview created", "rag_run_id": "%s"}', rid)
                return {
                    "run": run,
                    "transfer_preview": saved_preview,
                    "answer": None,
                    "prompt_contract": build_isolated_rag_prompt(assembled["packed"]["blocks"]),
                }

            return self._finish_generation(
                run=run,
                user_query=q,
                memories=assembled["memories"],
                packed_evidence=assembled["packed"]["packed_evidence"],
                citations=assembled["citations"],
                active_source_revisions=assembled["active_source_revisions"],
                blocks=assembled["packed"]["blocks"],
                start_time=t0,
                override_answer=override_answer,
            )

        except RagCancelledError as exc:
            run = self.repo.update_run(rid, state="cancelled", event_message=str(exc))
            logger.info('{"event": "generation cancelled", "rag_run_id": "%s"}', rid)
            return {"run": run, "answer": None}
        except Exception as exc:
            self.repo.update_run(rid, state="failed", event_message=str(exc))
            logger.info('{"event": "RAG run failed", "rag_run_id": "%s"}', rid)
            raise

    def _finish_generation(
        self,
        *,
        run: dict[str, Any],
        user_query: str,
        memories: list[dict[str, Any]],
        packed_evidence: list[dict[str, Any]],
        citations: list[dict[str, Any]],
        active_source_revisions: dict[str, str],
        blocks: list[dict[str, Any]],
        start_time: float,
        override_answer: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        rid = run["rag_run_id"]
        validate_rag_transition(run["state"], "generating")
        run = self.repo.update_run(rid, state="generating", event_message="Generating grounded answer")
        logger.info('{"event": "generation started", "rag_run_id": "%s"}', rid)

        prompt_contract = build_isolated_rag_prompt(blocks)
        answer_obj = generate_grounded_answer(
            rag_run_id=rid,
            user_query=user_query,
            packed_evidence=packed_evidence,
            citations=citations,
            memories=memories,
            override_answer=override_answer,
        )

        validate_rag_transition(run["state"], "validating-answer")
        run = self.repo.update_run(rid, state="validating-answer", event_message="Validating claims and citations")

        validation = validate_claims_and_citations(
            rag_run_id=rid,
            claims=answer_obj["claims"],
            citations=citations,
            active_source_revisions=active_source_revisions,
        )
        apply_unsupported_claim_policy(answer_obj["claims"])
        self.repo.persist_claims_citations_validation(
            rag_run_id=rid,
            claims=answer_obj["claims"],
            citations=citations,
            validation=validation,
        )

        if validation["unsupported_claim_count"] > 0:
            logger.info('{"event": "unsupported claim detected", "rag_run_id": "%s"}', rid)
        logger.info('{"event": "citation validation completed", "rag_run_id": "%s", "valid": %s}', rid, str(validation["valid"]).lower())

        final_state = "completed" if (validation["valid"] and not validation["warnings"]) else "completed-with-warnings"
        validate_rag_transition(run["state"], final_state)
        dur_ms = (time.perf_counter() - start_time) * 1000.0
        digest = hashlib.sha256((answer_obj.get("answer") or "").encode("utf-8")).hexdigest()
        run = self.repo.update_run(
            rid,
            state=final_state,
            evidence_count=len(packed_evidence),
            memory_count=len(memories),
            duration_ms=dur_ms,
            citation_count=validation["citation_count"],
            unsupported_claim_count=validation["unsupported_claim_count"],
            warning_count=len(validation["warnings"]),
            answer_summary_digest=digest,
            event_message="RAG run completed",
        )
        logger.info('{"event": "generation completed", "rag_run_id": "%s"}', rid)
        return {
            "run": run,
            "answer": answer_obj,
            "validation": validation,
            "prompt_contract": prompt_contract,
        }

    def approve_external_transfer(self, rag_run_id: str, *, expected_evidence_digest: str) -> dict[str, Any]:
        run = self.repo.get_run(rag_run_id)
        if run is None:
            raise KeyError(f"RAG run '{rag_run_id}' not found.")
        if run["state"] != "awaiting-external-approval":
            raise RagPolicyError(f"Run is in state '{run['state']}', not awaiting external approval.")
        preview = self.repo.get_transfer_preview(rag_run_id)
        if preview is None or preview["status"] != "pending":
            raise RagPolicyError("No pending external transfer preview found.")
        if preview["blocked_content"]:
            raise RagPolicyError("External transfer blocked due to sensitive/credential content.")
        if preview["evidence_digest"] != expected_evidence_digest:
            raise RagPolicyError("Evidence changed after transfer preview; approval rejected.")
        exp = datetime.fromisoformat(preview["expires_at"].replace("Z", "+00:00"))
        if exp <= datetime.now(timezone.utc):
            self.repo.update_transfer_preview_status(preview["preview_id"], "expired")
            raise RagPolicyError("External transfer approval expired.")

        self.repo.update_transfer_preview_status(preview["preview_id"], "approved")
        logger.info('{"event": "external transfer approved", "rag_run_id": "%s"}', rag_run_id)

        ev_blocks = [e for e in self.repo.get_evidence(rag_run_id) if e["included"]]
        citations = assign_run_citations(rag_run_id=rag_run_id, evidence_blocks=ev_blocks)
        active_revs = {e["source_id"]: e["source_revision_id"] for e in ev_blocks}
        blocks = self.repo.get_context_blocks(rag_run_id)
        return self._finish_generation(
            run=run,
            user_query="",
            memories=[],
            packed_evidence=ev_blocks,
            citations=citations,
            active_source_revisions=active_revs,
            blocks=blocks,
            start_time=time.perf_counter(),
        )

    def reject_external_transfer(self, rag_run_id: str) -> dict[str, Any]:
        run = self.repo.get_run(rag_run_id)
        if run is None:
            raise KeyError(f"RAG run '{rag_run_id}' not found.")
        preview = self.repo.get_transfer_preview(rag_run_id)
        if preview and preview["status"] == "pending":
            self.repo.update_transfer_preview_status(preview["preview_id"], "rejected")
        logger.info('{"event": "external transfer rejected", "rag_run_id": "%s"}', rag_run_id)
        return self.repo.update_run(rag_run_id, state="cancelled", event_message="External transfer rejected by user")

    def cancel_run(self, rag_run_id: str) -> dict[str, Any]:
        run = self.repo.get_run(rag_run_id)
        if run is None:
            raise KeyError(f"RAG run '{rag_run_id}' not found.")
        if run["state"] in TERMINAL_RAG_STATES:
            raise ValueError(f"Cannot cancel RAG run in terminal state '{run['state']}'.")
        updated = self.repo.update_run(rag_run_id, state="cancelled", event_message="Cancelled by user")
        logger.info('{"event": "generation cancelled", "rag_run_id": "%s"}', rag_run_id)
        return updated

    def list_runs(self, **filters: Any) -> list[dict[str, Any]]:
        return self.repo.list_runs(**filters)

    def get_run(self, rag_run_id: str) -> dict[str, Any] | None:
        return self.repo.get_run(rag_run_id)

    def get_evidence(self, rag_run_id: str) -> list[dict[str, Any]]:
        return self.repo.get_evidence(rag_run_id)

    def get_context(self, rag_run_id: str) -> list[dict[str, Any]]:
        return self.repo.get_context_blocks(rag_run_id)

    def get_claims(self, rag_run_id: str) -> list[dict[str, Any]]:
        return self.repo.get_claims(rag_run_id)

    def get_citations(self, rag_run_id: str) -> list[dict[str, Any]]:
        return self.repo.get_citations(rag_run_id)

    def get_validation(self, rag_run_id: str) -> dict[str, Any] | None:
        return self.repo.get_validation(rag_run_id)

    def export_evidence(self, rag_run_id: str, *, export_format: str = "json") -> dict[str, Any]:
        run = self.repo.get_run(rag_run_id)
        if run is None:
            raise KeyError(f"RAG run '{rag_run_id}' not found.")
        ev = self.repo.get_evidence(rag_run_id)
        cits = self.repo.get_citations(rag_run_id)
        claims = self.repo.get_claims(rag_run_id)
        content, digest = build_rag_evidence_export(
            rag_run=run,
            evidence_blocks=ev,
            citations=cits,
            claims=claims,
            export_format=export_format,
        )
        rec = self.repo.record_export(
            rag_run_id=rag_run_id,
            export_format=export_format,
            citation_count=len(cits),
            content_digest=digest,
        )
        logger.info('{"event": "evidence exported", "rag_run_id": "%s"}', rag_run_id)
        return {"record": rec, "content": content}
