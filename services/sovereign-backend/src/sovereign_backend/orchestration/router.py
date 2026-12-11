"""
Task Routing Service (Step 44).
Coordinates normalization, layered classification, candidate evaluation,
policy checks, transparent routing recommendation, approval, rejection, and expiration.
Never executes routes or calls external classifiers.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable
import uuid

from sovereign_backend.orchestration.capability_assessment import assess_capabilities
from sovereign_backend.orchestration.classification_reconciliation import reconcile_classifications
from sovereign_backend.orchestration.deterministic_classifier import classify_deterministically
from sovereign_backend.orchestration.local_classifier import run_optional_local_classifier
from sovereign_backend.orchestration.models import (
    CLASSIFIER_VERSION,
    DEFAULT_DECISION_TTL_SECONDS,
    ROUTER_VERSION,
    RequestOrigin,
    RequestedOutputKind,
    RouteType,
    RoutingDecisionRecord,
    RoutingDecisionState,
    TaskClassificationRecord,
    TaskRequestRecord,
)
from sovereign_backend.orchestration.policy_engine import evaluate_routing_policies
from sovereign_backend.orchestration.repository import TaskRoutingRepository
from sovereign_backend.orchestration.routing_candidates import evaluate_routing_candidates
from sovereign_backend.orchestration.sensitivity_assessment import assess_sensitivity
from sovereign_backend.orchestration.task_requests import normalize_task_request_input
from sovereign_backend.provider_security import ProviderSecurityService


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class TaskRoutingService:
    def __init__(
        self,
        db_path: Path | str,
        *,
        busy_timeout_ms: int = 5000,
        provider_security: ProviderSecurityService | None = None,
        local_classifier_fn: Callable[[str], dict[str, object] | None] | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms
        self._repo = TaskRoutingRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self._provider_security = provider_security
        self._local_classifier_fn = local_classifier_fn

    def create_task_request(
        self,
        *,
        request_text: str,
        project_id: str | None = None,
        workspace_id: str | None = None,
        session_id: str | None = None,
        request_origin: RequestOrigin = "session-composer",
        requested_output_kind: RequestedOutputKind = "text-response",
        explicit_provider_preference: str | None = None,
        explicit_local_preference: bool = True,
        allow_external_processing: bool = False,
    ) -> TaskRequestRecord:
        req = normalize_task_request_input(
            request_text=request_text,
            project_id=project_id,
            workspace_id=workspace_id,
            session_id=session_id,
            request_origin=request_origin,
            requested_output_kind=requested_output_kind,
            explicit_provider_preference=explicit_provider_preference,
            explicit_local_preference=explicit_local_preference,
            allow_external_processing=allow_external_processing,
        )
        return self._repo.save_task_request(req)

    def list_task_requests(
        self,
        *,
        project_id: str | None = None,
        status: str | None = None,
        limit: int = 50,
    ) -> list[TaskRequestRecord]:
        return self._repo.list_task_requests(project_id=project_id, status=status, limit=limit)

    def get_task_request(self, task_request_id: str) -> TaskRequestRecord | None:
        return self._repo.get_task_request(task_request_id)

    def classify_task_request(self, task_request_id: str) -> TaskClassificationRecord:
        req = self._repo.get_task_request(task_request_id)
        if req is None:
            raise LookupError(f"Task request '{task_request_id}' not found.")

        active_secrets = (
            tuple(self._provider_security.broker.lease_manager.list_active_secrets())
            if self._provider_security is not None
            else ()
        )
        sensitivity = assess_sensitivity(req.request_text, active_secrets=active_secrets)
        det = classify_deterministically(
            request_text=req.request_text,
            requested_output_kind=req.requested_output_kind,
            sensitivity_category=sensitivity.category,
        )
        local_cls = run_optional_local_classifier(
            request_text=req.request_text,
            has_secret_findings=sensitivity.has_secret_findings,
            local_classifier_fn=self._local_classifier_fn,
        )
        (
            intent,
            subtype,
            complexity,
            ambiguity,
            confidence,
            warnings,
        ) = reconcile_classifications(deterministic=det, local_model=local_cls)

        all_warnings = list(dict.fromkeys([*warnings, *sensitivity.warning_codes]))
        capabilities = assess_capabilities(
            primary_intent=intent,
            requested_output_kind=req.requested_output_kind,
            complexity_band=complexity,
            sensitivity_category=sensitivity.category,
            request_text=req.request_text,
        )
        cls = TaskClassificationRecord(
            classification_id=f"tcls-{uuid.uuid4().hex}",
            task_request_id=req.task_request_id,
            classifier_version=CLASSIFIER_VERSION,
            primary_intent=intent,
            intent_subtype=subtype,
            complexity_band=complexity,
            ambiguity_state=ambiguity,
            sensitivity_category=sensitivity.category,
            capability_requirements=capabilities,
            confidence=confidence,
            warning_codes=all_warnings,
            created_at=_utc_now().isoformat(),
        )
        return self._repo.save_classification(cls)

    def route_task_request(self, task_request_id: str) -> RoutingDecisionRecord:
        req = self._repo.get_task_request(task_request_id)
        if req is None:
            raise LookupError(f"Task request '{task_request_id}' not found.")
        cls = self._repo.get_latest_classification(task_request_id)
        if cls is None:
            cls = self.classify_task_request(task_request_id)

        now = _utc_now()
        now_iso = now.isoformat()
        self._repo.supersede_active_decisions(task_request_id, now_iso)

        decision_id = f"rdec-{uuid.uuid4().hex}"
        policy_evals = evaluate_routing_policies(
            routing_decision_id=decision_id,
            task_request=req,
            classification=cls,
            provider_security=self._provider_security,
        )
        candidates = evaluate_routing_candidates(
            db_path=self._db_path,
            busy_timeout_ms=self._busy_timeout_ms,
            routing_decision_id=decision_id,
            task_request=req,
            classification=cls,
            provider_security=self._provider_security,
        )

        # Determine recommended route with strict policy & local-first precedence
        reasons: list[str] = [f"Intent classified as {cls.primary_intent} ({cls.complexity_band})."]
        warnings = list(cls.warning_codes)
        recommended_type: RouteType
        recommended_target: str | None = None
        decision_state: RoutingDecisionState = "recommended"
        human_action_required = False
        summary: str

        eligible_local = [c for c in candidates if c.route_type == "local-model" and c.eligible]
        eligible_ext = [c for c in candidates if c.route_type == "external-provider" and c.eligible]

        if cls.primary_intent == "unsupported":
            recommended_type = "unsupported"
            decision_state = "recommended"
            human_action_required = False
            summary = "Request is unsupported by Sovereign AI Studio policies."
            reasons.append("Matched unsupported request policy.")
        elif cls.ambiguity_state == "clarification-required":
            recommended_type = "human-clarification"
            decision_state = "awaiting-confirmation"
            human_action_required = True
            summary = "Human clarification required before routing."
            reasons.append("Request is too ambiguous to route safely.")
        elif eligible_local:
            best = max(eligible_local, key=lambda c: c.score or 0.0)
            recommended_type = "local-model"
            recommended_target = best.target_id
            decision_state = "recommended"
            human_action_required = cls.sensitivity_category in ("credential-like", "regulated-or-high-risk")
            summary = f"Recommended: Local model profile '{best.target_display_name}'"
            reasons.append("Local-first policy selected an eligible local model profile.")
        elif eligible_ext and req.allow_external_processing and cls.sensitivity_category != "credential-like":
            best = max(eligible_ext, key=lambda c: c.score or 0.0)
            recommended_type = "external-provider"
            recommended_target = best.target_id
            decision_state = "awaiting-confirmation"
            human_action_required = True
            summary = f"Awaiting confirmation: External provider '{best.target_display_name}'"
            reasons.append("No eligible local model available; external provider requires explicit human confirmation.")
        elif cls.sensitivity_category == "credential-like" and req.allow_external_processing:
            recommended_type = "policy-blocked"
            decision_state = "recommended"
            human_action_required = False
            summary = "Blocked by policy: credential-like content cannot be routed externally."
            reasons.append("Credential-like content detected.")
        elif any(c.route_type == "future-specialist-agent" for c in candidates):
            spec = next(c for c in candidates if c.route_type == "future-specialist-agent")
            recommended_type = "future-specialist-agent"
            recommended_target = spec.target_id
            decision_state = "recommended"
            human_action_required = True
            summary = f"Deferred recommendation: {spec.target_display_name} (not executed in Step 44)."
            reasons.append("Complex multi-stage request mapped to future specialist class.")
        else:
            recommended_type = "policy-blocked" if req.allow_external_processing else "human-clarification"
            decision_state = "awaiting-confirmation"
            human_action_required = True
            summary = "No eligible local or external route available; human review required."
            reasons.append("Register a local model profile or review external provider settings.")

        expires_at = (now + timedelta(seconds=DEFAULT_DECISION_TTL_SECONDS)).isoformat()
        decision = RoutingDecisionRecord(
            routing_decision_id=decision_id,
            task_request_id=task_request_id,
            classification_id=cls.classification_id,
            router_version=ROUTER_VERSION,
            recommended_route_type=recommended_type,
            recommended_target_id=recommended_target,
            decision_state=decision_state,
            summary=summary,
            primary_reasons=reasons,
            warning_codes=warnings,
            human_action_required=human_action_required,
            expires_at=expires_at,
            revision=1,
            created_at=now_iso,
            updated_at=now_iso,
            candidates=candidates,
            policy_evaluations=policy_evals,
        )
        return self._repo.save_routing_decision(decision)

    def get_routing_decision(self, routing_decision_id: str) -> RoutingDecisionRecord | None:
        decision = self._repo.get_routing_decision(routing_decision_id)
        if decision is None:
            return None
        if decision.decision_state in ("draft", "recommended", "awaiting-confirmation"):
            if decision.expires_at <= _utc_now().isoformat():
                updated = self._repo.update_decision_state(
                    routing_decision_id=routing_decision_id,
                    new_state="expired",
                    updated_at=_utc_now().isoformat(),
                )
                return updated or decision
        return decision

    def approve_decision(
        self,
        routing_decision_id: str,
        *,
        expected_revision: int,
    ) -> RoutingDecisionRecord:
        decision = self.get_routing_decision(routing_decision_id)
        if decision is None:
            raise LookupError(f"Routing decision '{routing_decision_id}' not found.")
        if decision.decision_state == "expired":
            raise ValueError("Routing decision has expired; refresh before approving.")
        if decision.recommended_route_type in ("policy-blocked", "unsupported"):
            raise ValueError("Policy-blocked or unsupported routing decisions cannot be approved.")
        if decision.revision != expected_revision:
            raise ValueError("Revision mismatch; refresh the routing decision.")

        # Revalidate gateway state if external provider
        if decision.recommended_route_type == "external-provider" and self._provider_security is not None:
            gw = self._provider_security.state_controller.get_state()
            if gw.emergency_stopped or not gw.external_providers_enabled:
                self._repo.update_decision_state(
                    routing_decision_id=routing_decision_id,
                    new_state="expired",
                    updated_at=_utc_now().isoformat(),
                )
                raise ValueError("External gateway state changed; decision expired.")

        updated = self._repo.update_decision_state(
            routing_decision_id=routing_decision_id,
            new_state="approved",
            expected_revision=expected_revision,
            updated_at=_utc_now().isoformat(),
        )
        if updated is None:
            raise ValueError("Failed to approve routing decision due to concurrent update.")
        return updated

    def reject_decision(
        self,
        routing_decision_id: str,
        *,
        expected_revision: int,
    ) -> RoutingDecisionRecord:
        decision = self.get_routing_decision(routing_decision_id)
        if decision is None:
            raise LookupError(f"Routing decision '{routing_decision_id}' not found.")
        if decision.revision != expected_revision:
            raise ValueError("Revision mismatch; refresh the routing decision.")
        updated = self._repo.update_decision_state(
            routing_decision_id=routing_decision_id,
            new_state="rejected",
            expected_revision=expected_revision,
            updated_at=_utc_now().isoformat(),
        )
        if updated is None:
            raise ValueError("Failed to reject routing decision due to concurrent update.")
        return updated

    def refresh_decision(self, routing_decision_id: str) -> RoutingDecisionRecord:
        decision = self._repo.get_routing_decision(routing_decision_id)
        if decision is None:
            raise LookupError(f"Routing decision '{routing_decision_id}' not found.")
        return self.route_task_request(decision.task_request_id)
