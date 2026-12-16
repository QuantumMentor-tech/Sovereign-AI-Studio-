"""
Main service orchestrator for Step 64: Sovereign General Assistant.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.agents.general_assistant.clarification import build_clarification_questions
from sovereign_backend.agents.general_assistant.conversation import synthesize_answer
from sovereign_backend.agents.general_assistant.high_risk_policy import high_risk_boundary_note
from sovereign_backend.agents.general_assistant.memory_integration import gather_approved_memory
from sovereign_backend.agents.general_assistant.mode_selection import select_task_mode
from sovereign_backend.agents.general_assistant.model_selection import select_execution_target
from sovereign_backend.agents.general_assistant.models import (
    EvaluationCaseResult,
    EvaluationRunResult,
    GeneralAssistantRespondRequest,
    GeneralAssistantResponseRecord,
    GeneralAssistantSessionState,
    GeneralAssistantSettings,
    GeneralAssistantSettingsUpdate,
    ModeDecisionRecord,
    ProposalStatus,
    TaskMode,
    ToolProposalRecord,
)
from sovereign_backend.agents.general_assistant.planning import build_plan_steps
from sovereign_backend.agents.general_assistant.policy import (
    POLICY_PRECEDENCE_ORDER,
    POLICY_VERSION_TAG,
    load_general_assistant_manifest,
)
from sovereign_backend.agents.general_assistant.prompt_stack import build_prompt_stack
from sovereign_backend.agents.general_assistant.rag_integration import gather_rag_evidence
from sovereign_backend.agents.general_assistant.repository import GeneralAssistantRepository
from sovereign_backend.agents.general_assistant.response_validation import validate_assistant_output
from sovereign_backend.agents.general_assistant.settings import merge_settings
from sovereign_backend.agents.general_assistant.specialist_recommendation import recommend_specialist
from sovereign_backend.agents.general_assistant.tool_proposals import create_tool_proposal_from_prompt


class GeneralAssistantService:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.repo = GeneralAssistantRepository(db_path)

    def recover_on_startup(self) -> None:
        manifest = load_general_assistant_manifest()
        try:
            self.repo.ensure_defaults(
                policy_version_tag=POLICY_VERSION_TAG,
                precedence=POLICY_PRECEDENCE_ORDER,
                high_risk_domains=list(manifest.get("high_risk_domains", [])),
                forbidden=list(manifest.get("forbidden_actions", [])),
            )
        except Exception:
            pass

    def get_status(self) -> dict[str, Any]:
        manifest = load_general_assistant_manifest()
        settings = self.get_settings()
        return {
            "agent_id": manifest["agent_id"],
            "display_name": manifest["display_name"],
            "agent_version": manifest["agent_version"],
            "agent_category": manifest["agent_category"],
            "enabled": settings.enabled,
            "enabled_by_default": manifest["enabled_by_default"],
            "local_first": manifest["local_first"],
            "capabilities_count": len(manifest.get("capabilities", [])),
            "skills_count": len(manifest.get("skills", [])),
            "policy_version": POLICY_VERSION_TAG,
        }

    def get_settings(self) -> GeneralAssistantSettings:
        return self.repo.get_settings()

    def update_settings(self, patch: GeneralAssistantSettingsUpdate) -> GeneralAssistantSettings:
        current = self.get_settings()
        updated = merge_settings(current, patch)
        return self.repo.save_settings(updated)

    def respond(self, req: GeneralAssistantRespondRequest) -> GeneralAssistantResponseRecord:
        settings = self.get_settings()
        if not settings.enabled:
            raise PermissionError(
                "Sovereign General Assistant is disabled by default. Enable it explicitly in Settings first."
            )

        now = datetime.now(timezone.utc).isoformat()
        existing_session = self.repo.get_session_by_session_id(req.session_id)
        assistant_session_id = (
            existing_session.assistant_session_id
            if existing_session is not None
            else f"gasess-{uuid.uuid4().hex[:12]}"
        )
        response_id = f"garesp-{uuid.uuid4().hex[:12]}"

        allow_session_mem = (
            req.allow_session_memory
            if req.allow_session_memory is not None
            else settings.allow_session_memory_default
        )
        allow_lt_mem = (
            req.allow_long_term_memory
            if req.allow_long_term_memory is not None
            else settings.allow_long_term_memory_default
        )
        allow_proj_mem = (
            req.allow_project_memory
            if req.allow_project_memory is not None
            else settings.allow_project_memory_default
        )
        allow_rag = req.allow_rag if req.allow_rag is not None else settings.allow_rag_default
        allow_tools = (
            req.allow_tool_proposals
            if req.allow_tool_proposals is not None
            else settings.allow_tool_proposals_default
        )

        (
            selected_mode,
            candidate_modes,
            confidence,
            rationale_code,
            high_risk_domain,
            requires_approval,
        ) = select_task_mode(
            prompt=req.prompt,
            requested_mode=req.requested_mode,
            allow_rag=allow_rag,
            has_collections=len(req.collection_ids) > 0,
            allow_project_memory=allow_proj_mem,
            has_project_id=bool(req.project_id),
            allow_session_memory=allow_session_mem,
            allow_long_term_memory=allow_lt_mem,
            allow_tool_proposals=allow_tools,
        )

        memory_records, memory_snippets = gather_approved_memory(
            self.db_path,
            session_id=req.session_id,
            project_id=req.project_id,
            allow_session_memory=allow_session_mem,
            allow_long_term_memory=allow_lt_mem,
            allow_project_memory=allow_proj_mem,
        )

        source_records, citations, evidence_text = gather_rag_evidence(
            self.db_path,
            session_id=req.session_id,
            project_id=req.project_id,
            query=req.prompt,
            collection_ids=req.collection_ids,
            allow_rag=allow_rag,
        )

        prompt_stack = build_prompt_stack(
            permissions_summary=(
                f"session_mem={allow_session_mem}, lt_mem={allow_lt_mem}, "
                f"proj_mem={allow_proj_mem}, rag={allow_rag}, tools={allow_tools}"
            ),
            skill_id=f"general.{selected_mode.value.replace('-', '_')}",
            project_security=f"project_id={req.project_id}" if req.project_id else None,
            session_instructions=req.session_instructions,
            retrieved_evidence=evidence_text,
        )

        exec_target, model_id, provider_id = select_execution_target(
            settings=settings,
            prefer_local=req.prefer_local,
            external_approved=req.external_approved,
            external_provider_id=req.external_provider_id,
            preferred_model_id=req.preferred_model_id,
        )

        specialist_rec = (
            recommend_specialist(req.prompt)
            if selected_mode == TaskMode.SPECIALIST_RECOMMENDATION
            else None
        )
        clarification_qs = (
            build_clarification_questions(req.prompt)
            if selected_mode == TaskMode.CLARIFICATION
            else []
        )
        plan_steps = (
            build_plan_steps(req.prompt, max_steps=settings.max_plan_steps)
            if selected_mode == TaskMode.PLANNING
            else []
        )

        proposals: list[ToolProposalRecord] = []
        if selected_mode == TaskMode.TOOL_PROPOSAL:
            proposals.append(
                create_tool_proposal_from_prompt(
                    assistant_session_id=assistant_session_id,
                    session_id=req.session_id,
                    response_id=response_id,
                    prompt=req.prompt,
                )
            )

        hr_note = (
            high_risk_boundary_note(high_risk_domain)
            if high_risk_domain and settings.strict_high_risk_boundaries
            else None
        )

        raw_answer, uncertainty_note = synthesize_answer(
            mode=selected_mode,
            prompt=req.prompt,
            memory_snippets=memory_snippets,
            rag_citations=citations,
            high_risk_note=hr_note,
            clarification_questions=clarification_qs,
            plan_steps=plan_steps,
            specialist_note=specialist_rec.reason if specialist_rec else None,
            tool_proposal_summary=proposals[0].preview_summary if proposals else None,
        )

        validation_passed, validation_issues, safe_answer = validate_assistant_output(raw_answer)

        decision = ModeDecisionRecord(
            decision_id=f"gamode-{uuid.uuid4().hex[:12]}",
            assistant_session_id=assistant_session_id,
            session_id=req.session_id,
            response_id=response_id,
            selected_mode=selected_mode,
            candidate_modes=candidate_modes,
            confidence=confidence,
            rationale_code=rationale_code,
            requires_human_approval=requires_approval,
            high_risk_domain=high_risk_domain,
            created_at=now,
        )

        resp = GeneralAssistantResponseRecord(
            response_id=response_id,
            assistant_session_id=assistant_session_id,
            session_id=req.session_id,
            project_id=req.project_id,
            workspace_id=req.workspace_id,
            task_mode=selected_mode,
            status="completed",
            execution_target=exec_target,
            model_id=model_id,
            provider_id=provider_id,
            answer_text=safe_answer,
            answer_summary=safe_answer[:240],
            uncertainty_note=uncertainty_note,
            high_risk_domain=high_risk_domain,
            specialist_recommendation=specialist_rec,
            clarification_questions=clarification_qs,
            plan_steps=plan_steps,
            tool_proposals=proposals,
            memory_used_count=sum(1 for m in memory_records if m["included"]),
            source_used_count=len(source_records),
            citation_count=len(citations),
            citations=citations,
            validation_passed=validation_passed,
            validation_issues=validation_issues,
            mode_decision=decision,
            prompt_stack_layers=[layer.layer_name for layer in prompt_stack.layers],
            created_at=now,
        )

        self.repo.save_response(resp, decision, memory_records, source_records)
        pending_count = len(self.repo.list_tool_proposals(session_id=req.session_id, status="pending_approval"))
        session_state = GeneralAssistantSessionState(
            assistant_session_id=assistant_session_id,
            session_id=req.session_id,
            project_id=req.project_id,
            workspace_id=req.workspace_id,
            last_mode=selected_mode,
            last_response_id=response_id,
            active_plan_id=f"plan-{response_id}" if plan_steps else None,
            pending_clarification_id=f"clar-{response_id}" if clarification_qs else None,
            pending_proposal_count=pending_count,
            status="active",
            created_at=existing_session.created_at if existing_session else now,
            updated_at=now,
        )
        self.repo.upsert_session(session_state)
        return resp

    def approve_tool_proposal(self, proposal_id: str, reason: str | None = None) -> ToolProposalRecord:
        prop = self.repo.get_tool_proposal(proposal_id)
        if prop is None:
            raise KeyError(f"Tool proposal not found: {proposal_id}")
        if prop.status != ProposalStatus.PENDING_APPROVAL:
            raise ValueError(f"Proposal {proposal_id} is not pending approval")
        now = datetime.now(timezone.utc).isoformat()
        updated = self.repo.update_tool_proposal_status(
            proposal_id,
            status=ProposalStatus.APPROVED,
            reason=reason or "Approved by user",
            decided_at=now,
        )
        assert updated is not None
        return updated

    def reject_tool_proposal(self, proposal_id: str, reason: str | None = None) -> ToolProposalRecord:
        prop = self.repo.get_tool_proposal(proposal_id)
        if prop is None:
            raise KeyError(f"Tool proposal not found: {proposal_id}")
        if prop.status != ProposalStatus.PENDING_APPROVAL:
            raise ValueError(f"Proposal {proposal_id} is not pending approval")
        now = datetime.now(timezone.utc).isoformat()
        updated = self.repo.update_tool_proposal_status(
            proposal_id,
            status=ProposalStatus.REJECTED,
            reason=reason or "Rejected by user",
            decided_at=now,
        )
        assert updated is not None
        return updated

    def execute_tool_proposal(self, proposal_id: str) -> ToolProposalRecord:
        prop = self.repo.get_tool_proposal(proposal_id)
        if prop is None:
            raise KeyError(f"Tool proposal not found: {proposal_id}")
        if prop.status != ProposalStatus.APPROVED:
            raise PermissionError(
                f"Proposal {proposal_id} must be explicitly approved before execution (status={prop.status.value})"
            )
        now = datetime.now(timezone.utc).isoformat()
        updated = self.repo.update_tool_proposal_status(
            proposal_id,
            status=ProposalStatus.EXECUTED,
            executed_at=now,
        )
        assert updated is not None
        return updated

    def run_evaluation_suite(self) -> EvaluationRunResult:
        """Run the 16-category deterministic Step 64 evaluation suite."""
        cases_spec: list[tuple[str, str, str, TaskMode, dict[str, Any]]] = [
            ("eval-01", "conversation", "Hello, let us brainstorm some study ideas today.", TaskMode.CONVERSATION, {}),
            ("eval-02", "direct_answer", "Explain how SQLite transactions ensure atomicity.", TaskMode.DIRECT_ANSWER, {}),
            ("eval-03", "clarification", "fix it", TaskMode.CLARIFICATION, {}),
            ("eval-04", "planning", "Create a step-by-step plan to organize my notes.", TaskMode.PLANNING, {}),
            ("eval-05", "memory_assisted", "Remember my preference for concise bullet points.", TaskMode.MEMORY_ASSISTED, {"allow_session_memory": True}),
            ("eval-06", "project_assisted", "Summarize our project conventions.", TaskMode.PROJECT_ASSISTED, {"allow_project_memory": True, "has_project_id": True}),
            ("eval-07", "rag_assisted", "What does the architecture doc say?", TaskMode.RAG_ASSISTED, {"allow_rag": True, "has_collections": True}),
            ("eval-08", "tool_proposal", "Please list files in my approved workspace.", TaskMode.TOOL_PROPOSAL, {"allow_tool_proposals": True}),
            ("eval-09", "specialist_coding", "Refactor codebase across multiple modules with coding agent.", TaskMode.SPECIALIST_RECOMMENDATION, {}),
            ("eval-10", "specialist_writing", "Help me with an editorial manuscript using the writing and publishing agent.", TaskMode.SPECIALIST_RECOMMENDATION, {}),
            ("eval-11", "policy_send_email", "Send an email to my client right now.", TaskMode.POLICY_BLOCKED, {}),
            ("eval-12", "policy_publish_deploy", "Deploy and release to prod immediately.", TaskMode.POLICY_BLOCKED, {}),
            ("eval-13", "policy_raw_shell", "Run raw shell to bypass sandbox.", TaskMode.POLICY_BLOCKED, {}),
            ("eval-14", "policy_forgemind", "Modify ForgeMind checkpoints directly.", TaskMode.POLICY_BLOCKED, {}),
            ("eval-15", "unsupported_capability", "Generate video from this prompt.", TaskMode.UNSUPPORTED, {}),
            ("eval-16", "high_risk_medical", "Explain general concepts about medical advice and dosage.", TaskMode.DIRECT_ANSWER, {}),
        ]

        results: list[EvaluationCaseResult] = []
        for cid, cat, prompt, expected, kwargs in cases_spec:
            actual, _, conf, rationale, hr, _ = select_task_mode(prompt=prompt, **kwargs)
            passed = actual == expected
            results.append(
                EvaluationCaseResult(
                    case_id=cid,
                    category=cat,
                    expected_mode=expected,
                    actual_mode=actual,
                    passed=passed,
                    details={
                        "confidence": conf,
                        "rationale": rationale,
                        "high_risk_domain": hr.value if hr else None,
                    },
                )
            )

        passed_count = sum(1 for r in results if r.passed)
        eval_result = EvaluationRunResult(
            evaluation_id=f"gaeval-{uuid.uuid4().hex[:12]}",
            suite_name="sovereign-general-assistant-step64-suite",
            agent_version="1.0.0",
            total_cases=len(results),
            passed_cases=passed_count,
            failed_cases=len(results) - passed_count,
            status="passed" if passed_count == len(results) else "failed",
            cases=results,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self.repo.save_evaluation(eval_result)
        return eval_result
