"""
Authenticated API routes for Phase 7 Step 43:
API-Key Security, Privacy, Cost, and Usage Controls.
- Never returns secret values, encrypted blobs, or vault paths.
- Never accepts raw unvalidated provider payloads.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.provider_security import ProviderSecurityService
from sovereign_backend.provider_security.models import (
    BudgetScope,
    ConsentScope,
    PrivacyPolicyState,
    StorageMode,
    UnknownCostPolicy,
)

__all__ = ["provider_security_router"]
provider_security_router = APIRouter()


class ActivateCredentialLeaseRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider_id: str = Field(min_length=1, max_length=120)
    secret_value: str = Field(min_length=1, max_length=4096)
    display_label: str = Field(min_length=1, max_length=120)
    storage_mode: StorageMode = "os-encrypted"
    credential_id: Optional[str] = Field(default=None, max_length=120)
    ttl_seconds: Optional[int] = Field(default=None, ge=30, le=3600)


class GatewayStateUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    external_providers_enabled: Optional[bool] = None
    privacy_policy_state: Optional[PrivacyPolicyState] = None
    max_concurrent_global: Optional[int] = Field(default=None, ge=1, le=16)
    max_concurrent_per_provider: Optional[int] = Field(default=None, ge=1, le=8)
    max_queued_requests: Optional[int] = Field(default=None, ge=0, le=100)


class PrivacyConsentCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider_id: str = Field(min_length=1, max_length=120)
    scope: ConsentScope
    session_id: Optional[str] = Field(default=None, max_length=120)
    data_categories: list[str] = Field(
        default_factory=lambda: ["selected_prompt", "system_instruction"],
        max_length=20,
    )
    expires_at: Optional[str] = Field(default=None, max_length=80)


class OutboundPreviewMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["system", "user", "assistant"] = "user"
    content: str = Field(max_length=200_000)


class OutboundPreviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider_id: str = Field(min_length=1, max_length=120)
    provider_model_id: str = Field(min_length=1, max_length=200)
    system_instruction: Optional[str] = Field(default=None, max_length=64_000)
    messages: list[OutboundPreviewMessage] = Field(max_length=200)
    max_output_tokens: int = Field(default=1024, ge=1, le=131_072)
    session_id: Optional[str] = Field(default=None, max_length=120)
    explicit_once_consent: bool = False
    override_secret_scan: bool = False
    unknown_cost_confirmed: bool = False


class PricingProfileUpsertRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pricing_profile_id: Optional[str] = Field(default=None, max_length=120)
    provider_id: str = Field(min_length=1, max_length=120)
    provider_model_pattern: str = Field(min_length=1, max_length=200)
    currency: str = Field(default="USD", min_length=3, max_length=8)
    input_cost_per_million_tokens: int = Field(ge=0)
    output_cost_per_million_tokens: int = Field(ge=0)
    cached_input_cost_per_million_tokens: Optional[int] = Field(default=None, ge=0)
    reasoning_cost_per_million_tokens: Optional[int] = Field(default=None, ge=0)
    effective_from: Optional[str] = Field(default=None, max_length=80)
    effective_until: Optional[str] = Field(default=None, max_length=80)
    source_label: str = Field(default="user-configured", min_length=1, max_length=120)


class BudgetPolicyUpsertRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    budget_policy_id: Optional[str] = Field(default=None, max_length=120)
    scope: BudgetScope
    provider_id: Optional[str] = Field(default=None, max_length=120)
    provider_model_pattern: Optional[str] = Field(default=None, max_length=200)
    currency: str = Field(default="USD", min_length=3, max_length=8)
    soft_limit_minor_units: Optional[int] = Field(default=None, ge=0)
    hard_limit_minor_units: Optional[int] = Field(default=None, ge=0)
    warning_threshold_percent: int = Field(default=80, ge=1, le=100)
    reset_time_zone: str = Field(default="UTC", min_length=1, max_length=64)
    unknown_cost_policy: UnknownCostPolicy = "confirm"
    enabled: bool = True


def _get_service(request: Request) -> ProviderSecurityService:
    svc = getattr(request.app.state, "provider_security_service", None)
    if svc is None:
        raise HTTPException(status_code=503, detail="Provider security service unavailable.")
    return svc


@provider_security_router.post("/api/v1/internal/provider-credentials/activate")
def activate_credential_lease(
    body: ActivateCredentialLeaseRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        meta, lease = svc.broker.activate_credential(
            provider_id=body.provider_id,
            secret_value=body.secret_value,
            display_label=body.display_label,
            storage_mode=body.storage_mode,
            credential_id=body.credential_id,
            ttl_seconds=body.ttl_seconds,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    svc.audit.log_event(
        event_type="credential_activated",
        provider_id=body.provider_id,
        detail_code=body.storage_mode,
    )
    return {
        "metadata": asdict(meta),
        "lease": asdict(lease),
    }


@provider_security_router.delete("/api/v1/internal/provider-credentials/{lease_id}")
def revoke_credential_lease(
    lease_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    revoked = svc.broker.revoke_lease(lease_id)
    return {"revoked": revoked, "lease_id": lease_id}


@provider_security_router.get("/api/v1/provider-credentials/metadata")
def list_credential_metadata(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    items = [asdict(m) for m in svc.broker.list_metadata()]
    return {"items": items}


@provider_security_router.post("/api/v1/provider-credentials/{provider_id}/revoke")
def revoke_provider_credential(
    provider_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    revoked = svc.broker.revoke_provider_credential(provider_id)
    svc.audit.log_event(event_type="credential_revoked", provider_id=provider_id)
    return {"revoked": revoked, "provider_id": provider_id}


@provider_security_router.delete("/api/v1/provider-credentials/{provider_id}")
def delete_provider_credential(
    provider_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    deleted = svc.broker.delete_provider_credential(provider_id)
    svc.audit.log_event(event_type="credential_deleted", provider_id=provider_id)
    return {"deleted": deleted, "provider_id": provider_id}


@provider_security_router.get("/api/v1/provider-security/state")
def get_gateway_security_state(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    return {
        "state": asdict(svc.state_controller.get_state()),
        "concurrency": asdict(svc.concurrency.snapshot()),
    }


@provider_security_router.put("/api/v1/provider-security/state")
def update_gateway_security_state(
    body: GatewayStateUpdateRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    state = svc.state_controller.update_state(
        external_providers_enabled=body.external_providers_enabled,
        privacy_policy_state=body.privacy_policy_state,
        max_concurrent_global=body.max_concurrent_global,
        max_concurrent_per_provider=body.max_concurrent_per_provider,
        max_queued_requests=body.max_queued_requests,
    )
    svc.concurrency.update_limits(
        max_concurrent_global=state.max_concurrent_global,
        max_concurrent_per_provider=state.max_concurrent_per_provider,
        max_queued_requests=state.max_queued_requests,
    )
    return {
        "state": asdict(state),
        "concurrency": asdict(svc.concurrency.snapshot()),
    }


@provider_security_router.post("/api/v1/provider-security/emergency-stop")
def trigger_emergency_stop(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    result = svc.state_controller.trigger_emergency_stop()
    return {
        "state": asdict(result["state"]),  # type: ignore[arg-type]
        "cleared_leases": result["cleared_leases"],
        "cancelled_requests": result["cancelled_requests"],
    }


@provider_security_router.get("/api/v1/provider-security/consents")
def list_privacy_consents(
    request: Request,
    provider_id: Optional[str] = Query(default=None),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    return {
        "items": [asdict(c) for c in svc.privacy_policy.list_consents(provider_id=provider_id)]
    }


@provider_security_router.post("/api/v1/provider-security/consents")
def grant_privacy_consent(
    body: PrivacyConsentCreateRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        consent = svc.privacy_policy.grant_consent(
            provider_id=body.provider_id,
            scope=body.scope,
            session_id=body.session_id,
            data_categories=body.data_categories,
            expires_at=body.expires_at,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"consent": asdict(consent)}


@provider_security_router.delete("/api/v1/provider-security/consents/{consent_id}")
def revoke_privacy_consent(
    consent_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    return {"revoked": svc.privacy_policy.revoke_consent(consent_id), "consent_id": consent_id}


@provider_security_router.post("/api/v1/provider-security/outbound-preview")
def preview_outbound_payload(
    body: OutboundPreviewRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    preview = svc.privacy_policy.evaluate_outbound_request(
        provider_id=body.provider_id,
        provider_model_id=body.provider_model_id,
        system_instruction=body.system_instruction,
        messages=[{"role": m.role, "content": m.content} for m in body.messages],
        max_output_tokens=body.max_output_tokens,
        session_id=body.session_id,
        explicit_once_consent=body.explicit_once_consent,
        override_secret_scan=body.override_secret_scan,
        unknown_cost_confirmed=body.unknown_cost_confirmed,
    )
    return {"preview": asdict(preview)}


@provider_security_router.get("/api/v1/provider-security/usage")
def list_usage_events(
    request: Request,
    provider_id: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    items = svc.usage_ledger.list_events(provider_id=provider_id, status=status, limit=limit)
    return {"items": [asdict(e) for e in items]}


@provider_security_router.get("/api/v1/provider-security/usage/summary")
def summarize_usage(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    return {"summary": svc.usage_ledger.summarize()}


@provider_security_router.get("/api/v1/provider-security/pricing")
def list_pricing_profiles(
    request: Request,
    provider_id: Optional[str] = Query(default=None),
    include_archived: bool = Query(default=False),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    items = svc.pricing.list_profiles(provider_id=provider_id, include_archived=include_archived)
    return {"items": [asdict(p) for p in items]}


@provider_security_router.post("/api/v1/provider-security/pricing")
def upsert_pricing_profile(
    body: PricingProfileUpsertRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        profile = svc.pricing.upsert_profile(
            provider_id=body.provider_id,
            provider_model_pattern=body.provider_model_pattern,
            currency=body.currency,
            input_cost_per_million_tokens=body.input_cost_per_million_tokens,
            output_cost_per_million_tokens=body.output_cost_per_million_tokens,
            cached_input_cost_per_million_tokens=body.cached_input_cost_per_million_tokens,
            reasoning_cost_per_million_tokens=body.reasoning_cost_per_million_tokens,
            effective_from=body.effective_from,
            effective_until=body.effective_until,
            source_label=body.source_label,
            pricing_profile_id=body.pricing_profile_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"profile": asdict(profile)}


@provider_security_router.get("/api/v1/provider-security/budgets")
def list_budget_policies(
    request: Request,
    enabled_only: bool = Query(default=False),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    return {"items": [asdict(b) for b in svc.budgets.list_policies(enabled_only=enabled_only)]}


@provider_security_router.post("/api/v1/provider-security/budgets")
def upsert_budget_policy(
    body: BudgetPolicyUpsertRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        policy = svc.budgets.upsert_policy(
            scope=body.scope,
            currency=body.currency,
            provider_id=body.provider_id,
            provider_model_pattern=body.provider_model_pattern,
            soft_limit_minor_units=body.soft_limit_minor_units,
            hard_limit_minor_units=body.hard_limit_minor_units,
            warning_threshold_percent=body.warning_threshold_percent,
            reset_time_zone=body.reset_time_zone,
            unknown_cost_policy=body.unknown_cost_policy,
            enabled=body.enabled,
            budget_policy_id=body.budget_policy_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"policy": asdict(policy)}


@provider_security_router.get("/api/v1/provider-security/audit")
def list_policy_audit_events(
    request: Request,
    provider_id: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict[str, object]:
    svc = _get_service(request)
    return {
        "items": [asdict(a) for a in svc.audit.list_events(limit=limit, provider_id=provider_id)]
    }
