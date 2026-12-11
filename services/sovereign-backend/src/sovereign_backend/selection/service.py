"""
Model Selection, Confidence, and Fallback Routing Service (Phase 8 Step 47).
Produces policy-filtered target selections and ordered fallback routes only.
Never executes models, providers, agents, skills, or plans.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
import uuid

from sovereign_backend.agents import AgentRegistryService
from sovereign_backend.database.connection import open_connection
from sovereign_backend.orchestration.repository import TaskRoutingRepository
from sovereign_backend.planning.repository import PlanningRepository
from sovereign_backend.provider_security import ProviderSecurityService
from sovereign_backend.selection.capability_matcher import evaluate_capability_match
from sovereign_backend.selection.confidence import compute_selection_confidence
from sovereign_backend.selection.context_fit import evaluate_context_fit
from sovereign_backend.selection.cost_fit import evaluate_cost_fit
from sovereign_backend.selection.fallback_policy import build_fallback_route
from sovereign_backend.selection.models import (
    ConfidenceEvidenceRecord,
    DEFAULT_SELECTION_TTL_SECONDS,
    ModelSelectionDecisionRecord,
    ModelSelectionRequestRecord,
    SCORING_POLICY_ID,
    SCORING_POLICY_VERSION,
    SelectionCandidateRecord,
)
from sovereign_backend.selection.privacy_fit import evaluate_privacy_fit
from sovereign_backend.selection.provider_fit import evaluate_provider_fit
from sovereign_backend.selection.repository import ModelSelectionRepository
from sovereign_backend.selection.resource_fit import evaluate_local_resource_fit
from sovereign_backend.selection.scoring import FACTOR_WEIGHTS, score_candidate


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ModelSelectionService:
    def __init__(
        self,
        db_path: Path | str,
        *,
        busy_timeout_ms: int = 5000,
        provider_security: ProviderSecurityService | None = None,
        agent_registry: AgentRegistryService | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms
        self._repo = ModelSelectionRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self._planning_repo = PlanningRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self._routing_repo = TaskRoutingRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self._provider_security = provider_security
        self._agent_registry = agent_registry
        self._repo.ensure_policy_version(
            scoring_policy_id=SCORING_POLICY_ID,
            scoring_policy_version=SCORING_POLICY_VERSION,
            factor_weights=FACTOR_WEIGHTS,
            hard_constraints=[
                "plan_must_be_approved",
                "agent_must_be_enabled",
                "skill_must_be_assigned",
                "policy_blocks_cannot_be_overridden_by_score",
            ],
        )

    def create_selection_request(
        self,
        *,
        plan_step_id: str,
        agent_id: str,
        skill_id: str,
        required_input_tokens: int = 512,
        requested_output_tokens: int = 512,
    ) -> ModelSelectionRequestRecord:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            step_row = conn.execute(
                "SELECT plan_id, step_kind, required_capabilities_json FROM sovereign_execution_plan_steps WHERE plan_step_id = ?",
                (plan_step_id,),
            ).fetchone()
        if step_row is None:
            raise LookupError(f"Plan step '{plan_step_id}' not found.")
        plan = self._planning_repo.get_plan(str(step_row["plan_id"]))
        if plan is None:
            raise LookupError("Parent execution plan not found.")
        if plan.state != "approved":
            raise ValueError("Execution plan must be approved before model selection.")

        if self._agent_registry is None:
            raise ValueError("Agent registry service unavailable.")
        agent = self._agent_registry.agents.get_agent(agent_id)
        if agent is None:
            raise LookupError(f"Agent '{agent_id}' not found.")
        if not agent.enabled:
            raise ValueError(f"Agent '{agent_id}' must be enabled before selection.")
        skill = self._agent_registry.skills.get_skill(skill_id)
        if skill is None:
            raise LookupError(f"Skill '{skill_id}' not found.")
        assignments = self._agent_registry.list_agent_skills(agent_id)
        if not any(a.skill_id == skill_id for a in assignments):
            raise ValueError(f"Skill '{skill_id}' is not assigned to agent '{agent_id}'.")

        cls = self._routing_repo.get_latest_classification(plan.task_request_id)
        task_req = self._routing_repo.get_task_request(plan.task_request_id)
        sensitivity = cls.sensitivity_category if cls else "internal"
        local_only = task_req.explicit_local_preference if task_req else True
        external_allowed = task_req.allow_external_processing if task_req else False

        import json
        step_caps = json.loads(str(step_row["required_capabilities_json"]))
        skill_caps = [str(c) for c in (skill.manifest.get("capabilities") or [])]  # type: ignore[union-attr]
        req_caps = list(dict.fromkeys([*step_caps, *skill_caps]))

        now_iso = _utc_now().isoformat()
        req = ModelSelectionRequestRecord(
            selection_request_id=f"selreq-{uuid.uuid4().hex}",
            task_request_id=plan.task_request_id,
            routing_decision_id=plan.routing_decision_id,
            plan_id=plan.plan_id,
            plan_revision=plan.revision,
            plan_step_id=plan_step_id,
            agent_id=agent.agent_id,
            agent_version=agent.current_version,
            skill_id=skill.skill_id,
            skill_version=skill.current_version,
            required_capabilities=req_caps,
            required_input_tokens=max(1, required_input_tokens),
            requested_output_tokens=max(1, requested_output_tokens),
            required_output_kind=str(step_row["step_kind"]),
            sensitivity_category=sensitivity,
            local_only=local_only,
            external_allowed=external_allowed,
            revision=1,
            created_at=now_iso,
        )
        return self._repo.save_request(req)

    def get_request(self, selection_request_id: str) -> ModelSelectionRequestRecord | None:
        return self._repo.get_request(selection_request_id)

    def evaluate_selection(self, selection_request_id: str) -> ModelSelectionDecisionRecord:
        req = self._repo.get_request(selection_request_id)
        if req is None:
            raise LookupError(f"Selection request '{selection_request_id}' not found.")

        now = _utc_now()
        now_iso = now.isoformat()
        expires_iso = (now + timedelta(seconds=DEFAULT_SELECTION_TTL_SECONDS)).isoformat()
        decision_id = f"seldec-{uuid.uuid4().hex}"

        candidates: list[SelectionCandidateRecord] = []
        evidence: list[ConfidenceEvidenceRecord] = []

        # 1. Local model profile candidates
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            local_rows = conn.execute(
                """
                SELECT p.profile_id, p.model_id, p.name AS profile_name, p.context_size,
                       p.runtime_adapter_id, m.name AS model_name
                FROM sovereign_model_profiles p
                JOIN sovereign_models m ON m.model_id = p.model_id
                WHERE p.status = 'active' AND m.status = 'active'
                ORDER BY p.is_default DESC, p.updated_at DESC
                LIMIT 10
                """
            ).fetchall()

        for lr in local_rows:
            cid = f"scand-{uuid.uuid4().hex}"
            pid = str(lr["profile_id"])
            mid = str(lr["model_id"])
            ctx = int(lr["context_size"])
            display = f"{lr['model_name']} ({lr['profile_name']})"

            cap_match, missing_caps = evaluate_capability_match(
                required_capabilities=req.required_capabilities,
                available_capabilities={
                    "natural-language-generation",
                    "structured-output",
                    "code-generation",
                    "code-analysis",
                    "local-model-access",
                },
                future_only_capabilities={"future-tool-use", "future-agent-use", "web-research"},
            )
            ctx_fit, ctx_msg = evaluate_context_fit(
                required_input_tokens=req.required_input_tokens,
                requested_output_tokens=req.requested_output_tokens,
                context_limit=ctx,
            )
            res_fit, res_msg = evaluate_local_resource_fit(
                estimated_memory_bytes=None,
                available_memory_bytes=None,
                compatibility_status="compatible",
            )
            priv_fit, priv_msg = evaluate_privacy_fit(
                is_local=True,
                sensitivity_category=req.sensitivity_category,
                local_only=req.local_only,
                external_allowed=req.external_allowed,
            )
            cost_fit, _ = evaluate_cost_fit(
                is_local=True,
                budget_allowed=True,
                budget_blocked_reasons=[],
                budget_warnings=[],
                cost_confidence="not-applicable",
            )
            blocking: list[str] = []
            warnings: list[str] = []
            if cap_match == "not-matched" or missing_caps:
                blocking.append(f"Missing capabilities: {', '.join(missing_caps)}")
            if ctx_fit == "does-not-fit" and ctx_msg:
                blocking.append(ctx_msg)
            elif ctx_msg:
                warnings.append(ctx_msg)
            if res_msg:
                warnings.append(res_msg)

            eligible = len(blocking) == 0
            conf = compute_selection_confidence(
                eligible=eligible,
                capability_match=cap_match,
                context_fit=ctx_fit,
                resource_fit=res_fit,
                privacy_fit=priv_fit,
                cost_fit=cost_fit,
                has_critical_warnings=False,
            )
            score, breakdown = score_candidate(
                eligible=eligible,
                is_local=True,
                local_only=req.local_only,
                capability_match=cap_match,
                context_fit=ctx_fit,
                resource_fit=res_fit,
                privacy_fit=priv_fit,
                cost_fit=cost_fit,
                confidence=conf,
            )
            candidates.append(
                SelectionCandidateRecord(
                    candidate_id=cid,
                    selection_decision_id=decision_id,
                    execution_target_kind="local-model-profile",
                    execution_target_id=pid,
                    runtime_or_provider_id=str(lr["runtime_adapter_id"]),
                    model_id=mid,
                    profile_id=pid,
                    eligible=eligible,
                    score=score,
                    capability_match=cap_match,
                    context_fit=ctx_fit,
                    resource_fit=res_fit,
                    provider_fit="ready",
                    privacy_fit=priv_fit,
                    cost_fit=cost_fit,
                    confidence=conf,
                    blocking_reasons=blocking,
                    warning_codes=warnings,
                    score_breakdown=breakdown,
                    created_at=now_iso,
                    display_name=display,
                )
            )
            evidence.append(
                ConfidenceEvidenceRecord(
                    evidence_id=f"sevid-{uuid.uuid4().hex}",
                    selection_decision_id=decision_id,
                    candidate_id=cid,
                    evidence_type="verified_context_metadata",
                    evidence_source="sovereign_model_profiles",
                    confidence="verified",
                    observed_value=str(ctx),
                    safe_summary=f"Profile context limit is {ctx} tokens.",
                    observed_at=now_iso,
                    expires_at=expires_iso,
                )
            )

        # 2. External provider candidates (metadata-only; never activates credentials)
        gw_state = self._provider_security.state_controller.get_state() if self._provider_security else None
        cred_meta = (
            {m.provider_id: m for m in self._provider_security.broker.list_metadata()}
            if self._provider_security
            else {}
        )
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            prov_rows = conn.execute(
                "SELECT provider_id, display_name, enabled, availability_state FROM sovereign_external_providers ORDER BY provider_id ASC"
            ).fetchall()

        for pr in prov_rows:
            cid = f"scand-{uuid.uuid4().hex}"
            pid = str(pr["provider_id"])
            display = str(pr["display_name"])
            cmeta = cred_meta.get(pid)
            cred_valid = cmeta is not None and cmeta.credential_state not in ("missing", "revoked", "invalid", "disabled")
            prov_fit, prov_reasons = evaluate_provider_fit(
                global_enabled=bool(gw_state.external_providers_enabled) if gw_state else False,
                emergency_stopped=bool(gw_state.emergency_stopped) if gw_state else False,
                provider_enabled=bool(pr["enabled"]),
                availability_state=str(pr["availability_state"]),
                credential_valid=cred_valid,
            )
            priv_fit, priv_msg = evaluate_privacy_fit(
                is_local=False,
                sensitivity_category=req.sensitivity_category,
                local_only=req.local_only,
                external_allowed=req.external_allowed,
            )
            cost_fit = "cost-unknown"
            cost_msgs: list[str] = []
            if self._provider_security is not None:
                est_cost, _curr, _prof, cconf = self._provider_security.pricing.estimate_cost(
                    provider_id=pid,
                    provider_model_id="*",
                    input_tokens=req.required_input_tokens,
                    output_tokens=req.requested_output_tokens,
                    provider_reported=False,
                )
                beval = self._provider_security.budgets.evaluate_request(
                    provider_id=pid,
                    provider_model_id="*",
                    estimated_cost_minor_units=est_cost,
                    cost_confidence=cconf,
                    unknown_cost_confirmed=False,
                )
                cost_fit, cost_msgs = evaluate_cost_fit(
                    is_local=False,
                    budget_allowed=beval.allowed,
                    budget_blocked_reasons=beval.blocked_reasons,
                    budget_warnings=beval.warnings,
                    cost_confidence=cconf,
                )

            blocking = list(prov_reasons)
            if priv_fit == "external-blocked" and priv_msg:
                blocking.append(priv_msg)
            if cost_fit == "hard-limit-blocked":
                blocking.extend(cost_msgs)

            eligible = len(blocking) == 0
            conf = compute_selection_confidence(
                eligible=eligible,
                capability_match="matched",
                context_fit="fits",
                resource_fit="safe",
                privacy_fit=priv_fit,
                cost_fit=cost_fit,
                has_critical_warnings=bool(cost_msgs),
            )
            score, breakdown = score_candidate(
                eligible=eligible,
                is_local=False,
                local_only=req.local_only,
                capability_match="matched",
                context_fit="fits",
                resource_fit="safe",
                privacy_fit=priv_fit,
                cost_fit=cost_fit,
                confidence=conf,
            )
            candidates.append(
                SelectionCandidateRecord(
                    candidate_id=cid,
                    selection_decision_id=decision_id,
                    execution_target_kind="external-provider-model",
                    execution_target_id=pid,
                    runtime_or_provider_id=pid,
                    model_id=None,
                    profile_id=None,
                    eligible=eligible,
                    score=score,
                    capability_match="matched",
                    context_fit="fits",
                    resource_fit="safe",
                    provider_fit=prov_fit,
                    privacy_fit=priv_fit,
                    cost_fit=cost_fit,
                    confidence=conf,
                    blocking_reasons=blocking,
                    warning_codes=cost_msgs,
                    score_breakdown=breakdown,
                    created_at=now_iso,
                    display_name=display,
                )
            )

        eligible_list = [c for c in candidates if c.eligible]
        eligible_list.sort(key=lambda c: c.score, reverse=True)
        primary = eligible_list[0] if eligible_list else None
        fallback_route = build_fallback_route(
            selection_decision_id=decision_id,
            eligible_candidates=eligible_list,
        )

        decision = ModelSelectionDecisionRecord(
            selection_decision_id=decision_id,
            selection_request_id=selection_request_id,
            scoring_policy_id=SCORING_POLICY_ID,
            scoring_policy_version=SCORING_POLICY_VERSION,
            primary_candidate_id=primary.candidate_id if primary else None,
            selection_confidence=primary.confidence if primary else "low",
            decision_state="awaiting-permission-review",
            safe_summary=(
                f"Selected primary target {primary.execution_target_kind} ({primary.execution_target_id})"
                if primary
                else "No eligible execution target found; manual review required."
            ),
            warning_codes=[],
            expires_at=expires_iso,
            revision=1,
            created_at=now_iso,
            updated_at=now_iso,
            candidates=candidates,
            evidence=evidence,
            fallback_route=fallback_route,
        )
        return self._repo.save_decision(decision)

    def get_decision(self, selection_decision_id: str) -> ModelSelectionDecisionRecord | None:
        dec = self._repo.get_decision(selection_decision_id)
        if dec is None:
            return None
        if dec.decision_state in ("draft", "evaluating", "recommended", "awaiting-permission-review"):
            if dec.expires_at <= _utc_now().isoformat():
                updated = self._repo.update_decision_state(
                    selection_decision_id=selection_decision_id,
                    new_state="expired",
                )
                return updated or dec
        return dec

    def refresh_decision(self, selection_decision_id: str) -> ModelSelectionDecisionRecord:
        dec = self._repo.get_decision(selection_decision_id)
        if dec is None:
            raise LookupError(f"Selection decision '{selection_decision_id}' not found.")
        return self.evaluate_selection(dec.selection_request_id)

    def accept_for_gating(
        self, selection_decision_id: str, *, expected_revision: int
    ) -> ModelSelectionDecisionRecord:
        dec = self.get_decision(selection_decision_id)
        if dec is None:
            raise LookupError(f"Selection decision '{selection_decision_id}' not found.")
        if dec.decision_state == "expired":
            raise ValueError("Selection decision has expired; refresh before accepting.")
        if dec.revision != expected_revision:
            raise ValueError("Revision mismatch; refresh the selection decision.")
        updated = self._repo.update_decision_state(
            selection_decision_id=selection_decision_id,
            new_state="approved-for-gating",
            expected_revision=expected_revision,
        )
        if updated is None:
            raise ValueError("Concurrent update prevented accepting selection for gating.")
        return updated

    def reject_decision(
        self, selection_decision_id: str, *, expected_revision: int
    ) -> ModelSelectionDecisionRecord:
        dec = self.get_decision(selection_decision_id)
        if dec is None:
            raise LookupError(f"Selection decision '{selection_decision_id}' not found.")
        if dec.revision != expected_revision:
            raise ValueError("Revision mismatch; refresh the selection decision.")
        updated = self._repo.update_decision_state(
            selection_decision_id=selection_decision_id,
            new_state="rejected",
            expected_revision=expected_revision,
        )
        if updated is None:
            raise ValueError("Concurrent update prevented rejection.")
        return updated
