"""
Deny-by-default Authorization & Human-Approval Gate Service (Phase 8 Step 48).
Produces single-use time-bounded authorization grants for Step 49.
Never executes plans, agents, skills, or models.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
import uuid

from sovereign_backend.agents import AgentRegistryService
from sovereign_backend.authorization.approval_gates import (
    validate_approval_conditions,
    validate_approval_scope,
)
from sovereign_backend.authorization.grants import build_single_use_grant
from sovereign_backend.authorization.invalidation import check_grant_validity
from sovereign_backend.authorization.models import (
    APPROVAL_POLICY_VERSION,
    ApprovalRequestRecord,
    ApprovalScope,
    AuthorizationDecisionRecord,
    AuthorizationGrantRecord,
    AuthorizationSubject,
    PERMISSION_REGISTRY_VERSION,
    PROVIDER_POLICY_VERSION,
    RISK_POLICY_VERSION,
)
from sovereign_backend.authorization.permission_resolution import resolve_permissions
from sovereign_backend.authorization.repository import AuthorizationRepository
from sovereign_backend.authorization.risk_policy import (
    get_ttl_seconds_for_risk,
    is_risk_allowed,
)
from sovereign_backend.database.connection import open_connection
from sovereign_backend.orchestration.repository import TaskRoutingRepository
from sovereign_backend.planning.repository import PlanningRepository
from sovereign_backend.provider_security import ProviderSecurityService
from sovereign_backend.selection.repository import ModelSelectionRepository


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class AuthorizationService:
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
        self._repo = AuthorizationRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self._planning_repo = PlanningRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self._routing_repo = TaskRoutingRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self._selection_repo = ModelSelectionRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self._provider_security = provider_security
        self._agent_registry = agent_registry
        self._policy_version_id = self._repo.ensure_current_policy_version()

    def get_policies(self) -> dict[str, str]:
        return {
            "policy_version_id": self._policy_version_id,
            "permission_registry_version": PERMISSION_REGISTRY_VERSION,
            "approval_policy_version": APPROVAL_POLICY_VERSION,
            "risk_policy_version": RISK_POLICY_VERSION,
            "provider_policy_version": PROVIDER_POLICY_VERSION,
        }

    def evaluate_or_request_authorization(
        self,
        *,
        plan_step_id: str,
        selection_decision_id: str,
    ) -> AuthorizationDecisionRecord:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            step_row = conn.execute(
                "SELECT plan_id, title, risk_level FROM sovereign_execution_plan_steps WHERE plan_step_id = ?",
                (plan_step_id,),
            ).fetchone()
        if step_row is None:
            raise LookupError(f"Plan step '{plan_step_id}' not found.")

        plan = self._planning_repo.get_plan(str(step_row["plan_id"]))
        if plan is None or plan.state != "approved":
            return AuthorizationDecisionRecord(
                decision="denied",
                safe_summary="Denied: execution plan must be approved.",
                required_permissions=[],
                granted_permissions=[],
                denied_permissions=["plan-step.execute"],
                conditions={},
                human_action_required=False,
                expires_at=None,
            )

        sel_dec = self._selection_repo.get_decision(selection_decision_id)
        if sel_dec is None:
            raise LookupError(f"Selection decision '{selection_decision_id}' not found.")
        if sel_dec.decision_state in ("expired", "rejected", "invalid"):
            return AuthorizationDecisionRecord(
                decision="denied",
                safe_summary=f"Denied: selection decision is '{sel_dec.decision_state}'.",
                required_permissions=[],
                granted_permissions=[],
                denied_permissions=["plan-step.execute"],
                conditions={},
                human_action_required=False,
                expires_at=None,
            )

        sel_req = self._selection_repo.get_request(sel_dec.selection_request_id)
        if sel_req is None or sel_req.plan_step_id != plan_step_id:
            return AuthorizationDecisionRecord(
                decision="denied",
                safe_summary="Denied: selection request does not match plan step.",
                required_permissions=[],
                granted_permissions=[],
                denied_permissions=["plan-step.execute"],
                conditions={},
                human_action_required=False,
                expires_at=None,
            )

        primary = next(
            (c for c in sel_dec.candidates if c.candidate_id == sel_dec.primary_candidate_id),
            None,
        )
        if primary is None or not primary.eligible:
            return AuthorizationDecisionRecord(
                decision="denied",
                safe_summary="Denied: no eligible execution target selected.",
                required_permissions=[],
                granted_permissions=[],
                denied_permissions=["plan-step.execute"],
                conditions={},
                human_action_required=False,
                expires_at=None,
            )

        if self._agent_registry is None:
            raise ValueError("Agent registry service unavailable.")
        agent = self._agent_registry.agents.get_agent(sel_req.agent_id)
        skill = self._agent_registry.skills.get_skill(sel_req.skill_id)
        if agent is None or not agent.enabled or skill is None:
            return AuthorizationDecisionRecord(
                decision="denied",
                safe_summary="Denied: agent must be enabled and skill must exist.",
                required_permissions=[],
                granted_permissions=[],
                denied_permissions=["agent.invoke", "skill.invoke"],
                conditions={},
                human_action_required=False,
                expires_at=None,
            )

        step_risk = str(step_row["risk_level"])
        if not is_risk_allowed(step_risk) or not is_risk_allowed(agent.risk_level):
            return AuthorizationDecisionRecord(
                decision="denied",
                safe_summary="Denied: critical-risk actions cannot be authorized.",
                required_permissions=[],
                granted_permissions=[],
                denied_permissions=["plan-step.execute"],
                conditions={},
                human_action_required=False,
                expires_at=None,
            )

        is_external = primary.execution_target_kind == "external-provider-model"
        if is_external and self._provider_security is not None:
            gw = self._provider_security.state_controller.get_state()
            if gw.emergency_stopped or not gw.external_providers_enabled:
                return AuthorizationDecisionRecord(
                    decision="denied",
                    safe_summary="Denied: external providers are disabled or Emergency Stop is active.",
                    required_permissions=["external-provider.generate"],
                    granted_permissions=[],
                    denied_permissions=["external-provider.generate"],
                    conditions={},
                    human_action_required=False,
                    expires_at=None,
                )

        has_ext_fallback = bool(
            sel_dec.fallback_route
            and any(t.requires_step48_approval for t in sel_dec.fallback_route.targets)
        )
        skill_perms = [str(p) for p in (skill.manifest.get("required_permissions") or [])]  # type: ignore[union-attr]
        task_req = self._routing_repo.get_task_request(plan.task_request_id)
        project_id = task_req.project_id if task_req else None

        resolution = resolve_permissions(
            skill_required_permissions=skill_perms,
            target_kind=primary.execution_target_kind,
            plan_id=plan.plan_id,
            plan_step_id=plan_step_id,
            project_id=project_id,
            target_id=primary.execution_target_id,
            profile_id=primary.profile_id,
            provider_id=primary.runtime_or_provider_id if is_external else None,
            sensitivity_category=sel_req.sensitivity_category,
            step_risk_level=step_risk,
            has_external_fallback=has_ext_fallback,
        )
        self._repo.save_permission_requirement(
            plan_step_id=plan_step_id,
            selection_decision_id=selection_decision_id,
            res=resolution,
        )

        # Deny if any required permission is blocked or future/unavailable
        denied = [*resolution.blocked_permissions, *resolution.unavailable_permissions]
        if denied:
            return AuthorizationDecisionRecord(
                decision="denied",
                safe_summary=f"Denied: required permission(s) unavailable or blocked: {', '.join(denied)}.",
                required_permissions=resolution.required_permissions,
                granted_permissions=[],
                denied_permissions=denied,
                conditions={},
                human_action_required=False,
                expires_at=None,
            )

        ttl = get_ttl_seconds_for_risk(risk_level=step_risk, is_external=is_external)
        now = _utc_now()
        now_iso = now.isoformat()
        expires_iso = (now + timedelta(seconds=ttl)).isoformat()

        # Check existing approval requests for this step/selection
        existing_approvals = [
            a
            for a in self._repo.list_approvals_for_step(plan_step_id)
            if a.selection_decision_id == selection_decision_id
        ]
        gates_needed = list(resolution.human_approval_requirements)
        if not gates_needed and step_risk in ("low", "moderate") and not is_external:
            # Explicit human gate still created for persistent/step execution unless already approved
            gates_needed = ["persistent-change"]

        if not existing_approvals:
            for gk in gates_needed:
                req = ApprovalRequestRecord(
                    approval_request_id=f"apreq-{uuid.uuid4().hex}",
                    plan_id=plan.plan_id,
                    plan_revision=plan.revision,
                    plan_step_id=plan_step_id,
                    selection_decision_id=selection_decision_id,
                    agent_id=agent.agent_id,
                    agent_version=agent.current_version,
                    skill_id=skill.skill_id,
                    skill_version=skill.current_version,
                    gate_kind=gk,
                    risk_level=step_risk,
                    approval_scope="one-plan-step",
                    status="pending",
                    safe_action_summary=f"Execute step '{step_row['title']}' via {agent.display_name} / {skill.display_name}.",
                    data_categories=[sel_req.sensitivity_category],
                    target_summary=f"{primary.execution_target_kind}:{primary.execution_target_id}",
                    cost_summary=primary.cost_fit,
                    permission_summary=", ".join(resolution.required_permissions),
                    conditions={},
                    expires_at=expires_iso,
                    revision=1,
                    created_at=now_iso,
                    updated_at=now_iso,
                )
                self._repo.save_approval_request(req)
            existing_approvals = [
                a
                for a in self._repo.list_approvals_for_step(plan_step_id)
                if a.selection_decision_id == selection_decision_id
            ]

        if any(a.status in ("denied", "revoked") for a in existing_approvals):
            return AuthorizationDecisionRecord(
                decision="denied",
                safe_summary="Denied: human approval gate was denied or revoked.",
                required_permissions=resolution.required_permissions,
                granted_permissions=[],
                denied_permissions=resolution.required_permissions,
                conditions={},
                human_action_required=False,
                expires_at=None,
                approval_requests=existing_approvals,
            )

        if any(a.status not in ("approved", "approved-with-conditions") for a in existing_approvals):
            return AuthorizationDecisionRecord(
                decision="awaiting-human-approval",
                safe_summary="Awaiting human approval for required gate(s).",
                required_permissions=resolution.required_permissions,
                granted_permissions=[],
                denied_permissions=[],
                conditions={},
                human_action_required=True,
                expires_at=expires_iso,
                approval_requests=existing_approvals,
            )

        # All gates approved — issue single-use authorization grant!
        merged_conditions: dict[str, object] = {}
        for a in existing_approvals:
            merged_conditions.update(a.conditions)

        subject = AuthorizationSubject(
            subject_kind="agent-skill-binding",
            agent_id=agent.agent_id,
            agent_version=agent.current_version,
            skill_id=skill.skill_id,
            skill_version=skill.current_version,
            plan_id=plan.plan_id,
            plan_revision=plan.revision,
            plan_step_id=plan_step_id,
            selection_decision_id=selection_decision_id,
        )
        grant = build_single_use_grant(
            approval_request_ids=[a.approval_request_id for a in existing_approvals],
            subject=subject,
            permissions=resolution.required_permissions,
            resource_scopes=resolution.resource_scopes,
            conditions=merged_conditions,
            policy_version_id=self._policy_version_id,
            ttl_seconds=ttl,
        )
        saved_grant = self._repo.save_grant(grant)
        dec_type = "allowed-with-conditions" if merged_conditions else "allowed"
        return AuthorizationDecisionRecord(
            decision=dec_type,
            safe_summary="Authorized: single-use grant issued.",
            required_permissions=resolution.required_permissions,
            granted_permissions=resolution.required_permissions,
            denied_permissions=[],
            conditions=merged_conditions,
            human_action_required=False,
            expires_at=saved_grant.expires_at,
            approval_requests=existing_approvals,
            grant=saved_grant,
        )

    def list_approvals(
        self,
        *,
        status: str | None = None,
        gate_kind: str | None = None,
        plan_id: str | None = None,
        agent_id: str | None = None,
        limit: int = 50,
    ) -> list[ApprovalRequestRecord]:
        return self._repo.list_approval_requests(
            status=status,
            gate_kind=gate_kind,
            plan_id=plan_id,
            agent_id=agent_id,
            limit=limit,
        )

    def get_approval(self, approval_request_id: str) -> ApprovalRequestRecord | None:
        return self._repo.get_approval_request(approval_request_id)

    def approve_request(
        self,
        approval_request_id: str,
        *,
        expected_revision: int,
        approval_scope: ApprovalScope = "one-plan-step",
        conditions: dict[str, object] | None = None,
        confirmation: bool = True,
    ) -> ApprovalRequestRecord:
        if not confirmation:
            raise ValueError("Explicit confirmation=true is required to approve.")
        req = self._repo.get_approval_request(approval_request_id)
        if req is None:
            raise LookupError(f"Approval request '{approval_request_id}' not found.")
        if req.expires_at <= _utc_now().isoformat():
            raise ValueError("Approval request has expired.")
        if not is_risk_allowed(req.risk_level):
            raise ValueError("Critical-risk approval requests cannot be approved.")
        validate_approval_scope(req.gate_kind, approval_scope)
        validated_conds = validate_approval_conditions(conditions or {})
        new_status = "approved-with-conditions" if validated_conds else "approved"
        updated = self._repo.update_approval_decision(
            approval_request_id=approval_request_id,
            new_status=new_status,
            approval_scope=approval_scope,
            conditions=validated_conds,
            policy_version_id=self._policy_version_id,
            expected_revision=expected_revision,
        )
        if updated is None:
            raise ValueError("Revision mismatch or concurrent update.")
        return updated

    def deny_request(
        self, approval_request_id: str, *, expected_revision: int
    ) -> ApprovalRequestRecord:
        req = self._repo.get_approval_request(approval_request_id)
        if req is None:
            raise LookupError(f"Approval request '{approval_request_id}' not found.")
        updated = self._repo.update_approval_decision(
            approval_request_id=approval_request_id,
            new_status="denied",
            approval_scope=req.approval_scope,
            conditions={},
            policy_version_id=self._policy_version_id,
            expected_revision=expected_revision,
        )
        if updated is None:
            raise ValueError("Revision mismatch or concurrent update.")
        return updated

    def revoke_request(
        self, approval_request_id: str, *, expected_revision: int
    ) -> ApprovalRequestRecord:
        req = self._repo.get_approval_request(approval_request_id)
        if req is None:
            raise LookupError(f"Approval request '{approval_request_id}' not found.")
        updated = self._repo.update_approval_decision(
            approval_request_id=approval_request_id,
            new_status="revoked",
            approval_scope=req.approval_scope,
            conditions={},
            policy_version_id=self._policy_version_id,
            expected_revision=expected_revision,
        )
        if updated is None:
            raise ValueError("Revision mismatch or concurrent update.")
        return updated

    def get_grant(self, authorization_grant_id: str) -> AuthorizationGrantRecord | None:
        grant = self._repo.get_grant(authorization_grant_id)
        if grant is None:
            return None
        if grant.status == "active":
            agent_ok = True
            if self._agent_registry is not None:
                ag = self._agent_registry.agents.get_agent(grant.subject.agent_id)
                agent_ok = bool(ag and ag.enabled)
            valid, reason = check_grant_validity(
                grant,
                current_policy_version_id=self._policy_version_id,
                agent_enabled=agent_ok,
                provider_security=self._provider_security,
            )
            if not valid:
                new_state = "expired" if reason == "grant_expired" else "invalid"
                updated = self._repo.update_grant_status(
                    authorization_grant_id=authorization_grant_id,
                    new_status=new_state,  # type: ignore[arg-type]
                    reason_code=reason,
                )
                return updated or grant
        return grant

    def consume_grant(
        self,
        authorization_grant_id: str,
        *,
        plan_step_id: str,
        agent_id: str,
        skill_id: str,
    ) -> AuthorizationGrantRecord:
        """Single-consumption enforcement for Step 49."""
        grant = self.get_grant(authorization_grant_id)
        if grant is None:
            raise LookupError(f"Grant '{authorization_grant_id}' not found.")
        if grant.status != "active":
            raise ValueError(f"Grant is not active (status={grant.status}).")
        if (
            grant.subject.plan_step_id != plan_step_id
            or grant.subject.agent_id != agent_id
            or grant.subject.skill_id != skill_id
        ):
            raise ValueError("Grant subject mismatch; cannot reuse grant across step/agent/skill.")
        updated = self._repo.update_grant_status(
            authorization_grant_id=authorization_grant_id,
            new_status="consumed",
            expected_revision=grant.revision,
        )
        if updated is None:
            raise ValueError("Grant already consumed or modified concurrently.")
        return updated

    def revoke_grant(
        self, authorization_grant_id: str, *, expected_revision: int
    ) -> AuthorizationGrantRecord:
        grant = self._repo.get_grant(authorization_grant_id)
        if grant is None:
            raise LookupError(f"Grant '{authorization_grant_id}' not found.")
        updated = self._repo.update_grant_status(
            authorization_grant_id=authorization_grant_id,
            new_status="revoked",
            expected_revision=expected_revision,
            reason_code="user_revoked_grant",
        )
        if updated is None:
            raise ValueError("Revision mismatch or concurrent update.")
        return updated

    def refresh_grant(self, authorization_grant_id: str) -> AuthorizationDecisionRecord:
        grant = self._repo.get_grant(authorization_grant_id)
        if grant is None:
            raise LookupError(f"Grant '{authorization_grant_id}' not found.")
        return self.evaluate_or_request_authorization(
            plan_step_id=grant.subject.plan_step_id,
            selection_decision_id=grant.subject.selection_decision_id,
        )
