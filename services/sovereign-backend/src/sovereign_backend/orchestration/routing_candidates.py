"""
Candidate route evaluator (Step 44).
Evaluates local model profiles, external providers (metadata-only, never activating credentials),
human clarification, future specialist agents, unsupported, and policy-blocked routes.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import uuid

from sovereign_backend.database.connection import open_connection
from sovereign_backend.orchestration.models import (
    RoutingCandidateRecord,
    TaskClassificationRecord,
    TaskRequestRecord,
)
from sovereign_backend.orchestration.routing_scores import compute_candidate_score
from sovereign_backend.provider_security import ProviderSecurityService
from sovereign_backend.provider_security.outbound_preview import estimate_tokens_heuristic


def evaluate_routing_candidates(
    *,
    db_path: Path,
    busy_timeout_ms: int,
    routing_decision_id: str,
    task_request: TaskRequestRecord,
    classification: TaskClassificationRecord,
    provider_security: ProviderSecurityService | None,
) -> list[RoutingCandidateRecord]:
    now = datetime.now(timezone.utc).isoformat()
    candidates: list[RoutingCandidateRecord] = []
    est_in = estimate_tokens_heuristic(task_request.request_text)
    est_out = 1024

    # 1. Local model profile candidates (from sovereign_models + sovereign_model_profiles)
    with open_connection(db_path, busy_timeout_ms=busy_timeout_ms) as conn:
        rows = conn.execute(
            """
            SELECT p.profile_id, p.model_id, p.name, p.context_size, p.status AS profile_status,
                   m.name AS model_name, m.status AS model_status
            FROM sovereign_model_profiles p
            JOIN sovereign_models m ON m.model_id = p.model_id
            WHERE p.status = 'active' AND m.status = 'active'
            ORDER BY p.is_default DESC, p.updated_at DESC
            LIMIT 10
            """
        ).fetchall()

    for r in rows:
        profile_id = str(r["profile_id"])
        profile_name = str(r["name"])
        model_name = str(r["model_name"])
        ctx_size = int(r["context_size"])
        blocking: list[str] = []
        warnings: list[str] = []

        if classification.primary_intent == "unsupported":
            blocking.append("Request intent is unsupported.")
        if est_in + est_out > ctx_size:
            blocking.append(f"Estimated tokens ({est_in + est_out}) exceed profile context ({ctx_size}).")
        if "web-research" in classification.capability_requirements:
            warnings.append("Local model cannot perform live web research.")
        if "future-tool-use" in classification.capability_requirements:
            blocking.append("Local model runtime does not execute tools in Step 44.")

        eligible = len(blocking) == 0
        score, breakdown = compute_candidate_score(
            eligible=eligible,
            is_local=True,
            capability_ratio=0.9 if "web-research" not in classification.capability_requirements else 0.5,
            explicit_local_preference=task_request.explicit_local_preference,
            explicit_provider_match=False,
            context_fits=(est_in + est_out <= ctx_size),
            resource_fits=True,
            cost_free_or_within_budget=True,
            confidence_level=classification.confidence,
        )
        candidates.append(
            RoutingCandidateRecord(
                routing_candidate_id=f"rcand-{uuid.uuid4().hex}",
                routing_decision_id=routing_decision_id,
                route_type="local-model",
                target_id=profile_id,
                target_display_name=f"{model_name} ({profile_name})",
                eligible=eligible,
                score=score if eligible else 0.0,
                score_breakdown=breakdown,
                capability_matches=[
                    c for c in classification.capability_requirements if c not in ("web-research", "future-tool-use", "future-agent-use")
                ],
                blocking_reasons=blocking,
                warning_codes=warnings,
                privacy_state="local-only",
                cost_state="free-local",
                availability_state="available",
                estimated_input_tokens=est_in,
                estimated_output_tokens=est_out,
                created_at=now,
            )
        )

    # 2. External provider candidates (metadata-only; never activates credentials)
    with open_connection(db_path, busy_timeout_ms=busy_timeout_ms) as conn:
        prov_rows = conn.execute(
            """
            SELECT provider_id, display_name, enabled, availability_state
            FROM sovereign_external_providers
            ORDER BY provider_id ASC
            """
        ).fetchall()

    gw_state = provider_security.state_controller.get_state() if provider_security else None
    cred_meta_by_prov = (
        {m.provider_id: m for m in provider_security.broker.list_metadata()}
        if provider_security
        else {}
    )

    for pr in prov_rows:
        pid = str(pr["provider_id"])
        pname = str(pr["display_name"])
        prov_enabled = bool(pr["enabled"])
        avail = str(pr["availability_state"])
        blocking = []
        warnings = []

        if classification.primary_intent == "unsupported":
            blocking.append("Request intent is unsupported.")
        if classification.sensitivity_category == "credential-like":
            blocking.append("Credential-like content is blocked from external transmission.")
        if task_request.explicit_local_preference and not task_request.allow_external_processing:
            blocking.append("User requested local-only processing.")
        if not task_request.allow_external_processing:
            blocking.append("External processing is not enabled for this request.")
        if gw_state is not None:
            if gw_state.emergency_stopped:
                blocking.append("Emergency Stop is active.")
            elif not gw_state.external_providers_enabled:
                blocking.append("External providers are globally disabled.")
            if gw_state.privacy_policy_state in ("local-only", "external-blocked"):
                blocking.append(f"Privacy policy '{gw_state.privacy_policy_state}' blocks external routing.")
        if not prov_enabled:
            blocking.append(f"Provider '{pid}' is disabled.")

        cmeta = cred_meta_by_prov.get(pid)
        if cmeta is None or cmeta.credential_state in ("missing", "revoked", "invalid", "disabled"):
            blocking.append(f"No valid credential metadata for provider '{pid}'.")

        cost_state = "unknown"
        if provider_security is not None:
            est_cost, curr, _prof_id, conf = provider_security.pricing.estimate_cost(
                provider_id=pid,
                provider_model_id="*",
                input_tokens=est_in,
                output_tokens=est_out,
                provider_reported=False,
            )
            budget_eval = provider_security.budgets.evaluate_request(
                provider_id=pid,
                provider_model_id="*",
                estimated_cost_minor_units=est_cost,
                cost_confidence=conf,
                unknown_cost_confirmed=False,
            )
            if budget_eval.blocked_reasons:
                blocking.extend(budget_eval.blocked_reasons)
            warnings.extend(budget_eval.warnings)
            cost_state = f"{conf}:{est_cost} {curr}" if est_cost is not None else "unknown"

        eligible = len(blocking) == 0
        score, breakdown = compute_candidate_score(
            eligible=eligible,
            is_local=False,
            capability_ratio=1.0 if "future-tool-use" not in classification.capability_requirements else 0.7,
            explicit_local_preference=task_request.explicit_local_preference,
            explicit_provider_match=(task_request.explicit_provider_preference == pid),
            context_fits=True,
            resource_fits=True,
            cost_free_or_within_budget=True,
            confidence_level=classification.confidence,
        )
        candidates.append(
            RoutingCandidateRecord(
                routing_candidate_id=f"rcand-{uuid.uuid4().hex}",
                routing_decision_id=routing_decision_id,
                route_type="external-provider",
                target_id=pid,
                target_display_name=pname,
                eligible=eligible,
                score=score if eligible else 0.0,
                score_breakdown=breakdown,
                capability_matches=["natural-language-generation", "provider-access"],
                blocking_reasons=blocking,
                warning_codes=warnings,
                privacy_state="requires-explicit-consent",
                cost_state=cost_state,
                availability_state=avail,
                estimated_input_tokens=est_in,
                estimated_output_tokens=est_out,
                created_at=now,
            )
        )

    # 3. Future specialist agent recommendation (non-executable in Step 44)
    if classification.complexity_band == "multi-stage" or "future-agent-use" in classification.capability_requirements:
        candidates.append(
            RoutingCandidateRecord(
                routing_candidate_id=f"rcand-{uuid.uuid4().hex}",
                routing_decision_id=routing_decision_id,
                route_type="future-specialist-agent",
                target_id=f"specialist.{classification.primary_intent}",
                target_display_name=f"Future Specialist ({classification.primary_intent})",
                eligible=False,
                score=0.0,
                score_breakdown={},
                capability_matches=[],
                blocking_reasons=["Specialist agent execution is deferred to later Phase 8 steps."],
                warning_codes=["deferred_specialist_recommendation"],
                privacy_state="local-first",
                cost_state="unknown",
                availability_state="deferred",
                estimated_input_tokens=est_in,
                estimated_output_tokens=est_out,
                created_at=now,
            )
        )

    return candidates
