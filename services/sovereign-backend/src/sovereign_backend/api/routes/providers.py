"""
Unified External LLM Provider Gateway API endpoints — Step 38.
All endpoints require Bearer authentication.
Never returns credentials, never logs prompts or responses, and requires explicit user confirmation.
"""
from __future__ import annotations
from dataclasses import asdict
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.providers.gateway import ProviderGatewayService
from sovereign_backend.providers.models import (
    ProviderError,
    ProviderGenerateRequest,
    ProviderMessage,
)

__all__ = ["providers_router"]
providers_router = APIRouter()


class ProviderEnableRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled: bool


class ProviderCredentialRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    credential: Optional[str] = Field(default=None, max_length=4096)


class ProviderMessagePayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=32_000)
    content_type: Literal["text"] = "text"


class ProviderGeneratePayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    model_id: str = Field(min_length=1, max_length=256)
    messages: list[ProviderMessagePayload] = Field(min_length=1, max_length=100)
    system_instruction: Optional[str] = Field(default=None, max_length=16_000)
    maximum_output_tokens: Optional[int] = Field(default=1024, ge=1, le=8192)
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0)
    top_p: Optional[float] = Field(default=None, gt=0.0, le=1.0)
    top_k: Optional[int] = Field(default=None, ge=0, le=500)
    stop_sequences: list[str] = Field(default_factory=list, max_length=8)
    response_format: Literal["text", "json-object"] = "text"
    seed: Optional[int] = Field(default=None, ge=0, le=2_147_483_647)
    explicit_user_confirmed: bool = False
    request_id: Optional[str] = Field(default=None, max_length=128)


def _get_gateway(request: Request) -> ProviderGatewayService:
    gw = getattr(request.app.state, "provider_gateway_service", None)
    if gw is not None:
        return gw
    db = getattr(request.app.state, "db_manager", None)
    if db is None or db.status != "ready":
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(
                "database_unavailable",
                "Database not available.",
                request_id=req_id,
            ).model_dump(),
        )
    gw = ProviderGatewayService(db._config.db_path, busy_timeout_ms=db._config.busy_timeout_ms)
    request.app.state.provider_gateway_service = gw
    return gw


def _raise_provider_http(err: ProviderError, req_id: Optional[str]) -> None:
    status_map = {
        "provider-authentication-failed": 401,
        "provider-permission-denied": 403,
        "provider-model-not-found": 404,
        "provider-rate-limited": 429,
        "provider-quota-exhausted": 429,
        "provider-content-blocked": 422,
        "provider-invalid-request": 400,
        "provider-timeout": 504,
        "provider-unavailable": 503,
        "provider-protocol-error": 502,
        "provider-response-too-large": 502,
        "provider-stream-interrupted": 502,
        "provider-internal-error": 502,
    }
    raise HTTPException(
        status_code=status_map.get(err.category, 502),
        detail=make_error_envelope(err.category, err.safe_message, request_id=req_id).model_dump(),
    )


def _serialize_provider(rec) -> dict:
    d = asdict(rec)
    d["capabilities"]["disabled_capabilities"] = list(rec.capabilities.disabled_capabilities)
    return d


@providers_router.get("/api/v1/providers")
async def list_providers(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    gw = _get_gateway(request)
    providers = gw.list_providers()
    return {"providers": [_serialize_provider(p) for p in providers]}


@providers_router.post("/api/v1/providers/{provider_id}/enable")
async def set_provider_enabled(
    provider_id: str,
    body: ProviderEnableRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    gw = _get_gateway(request)
    rec = gw.set_enabled(provider_id, body.enabled)
    if rec is None:
        raise HTTPException(
            status_code=404,
            detail=make_error_envelope("not_found", "Provider not found.", request_id=req_id).model_dump(),
        )
    return {"provider": _serialize_provider(rec)}


@providers_router.post("/api/v1/providers/{provider_id}/credential")
async def set_provider_credential(
    provider_id: str,
    body: ProviderCredentialRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    gw = _get_gateway(request)
    if body.credential is None or body.credential.strip() == "":
        rec = gw.clear_credential(provider_id)
    else:
        try:
            rec = gw.set_credential(provider_id, body.credential)
        except ValueError as exc:
            raise HTTPException(
                status_code=400,
                detail=make_error_envelope("invalid_credential", str(exc), request_id=req_id).model_dump(),
            )
    if rec is None:
        raise HTTPException(
            status_code=404,
            detail=make_error_envelope("not_found", "Provider not found.", request_id=req_id).model_dump(),
        )
    return {"provider": _serialize_provider(rec)}


@providers_router.post("/api/v1/providers/{provider_id}/probe")
async def probe_provider(
    provider_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    gw = _get_gateway(request)
    try:
        res = gw.probe_provider(provider_id)
    except ProviderError as err:
        _raise_provider_http(err, req_id)
    return {"probe": asdict(res)}


@providers_router.get("/api/v1/providers/{provider_id}/models")
async def list_provider_models(
    provider_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    gw = _get_gateway(request)
    try:
        models = gw.list_models(provider_id, force_refresh=False)
    except ProviderError as err:
        _raise_provider_http(err, req_id)
    return {"models": [asdict(m) for m in models]}


@providers_router.post("/api/v1/providers/{provider_id}/models/refresh")
async def refresh_provider_models(
    provider_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    gw = _get_gateway(request)
    try:
        models = gw.list_models(provider_id, force_refresh=True)
    except ProviderError as err:
        _raise_provider_http(err, req_id)
    return {"models": [asdict(m) for m in models]}


@providers_router.post("/api/v1/providers/{provider_id}/generate")
async def generate_with_provider(
    provider_id: str,
    body: ProviderGeneratePayload,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    gw = _get_gateway(request)
    req = ProviderGenerateRequest(
        provider_id=provider_id,
        model_id=body.model_id,
        messages=tuple(
            ProviderMessage(role=m.role, content=m.content, content_type=m.content_type)
            for m in body.messages
        ),
        system_instruction=body.system_instruction,
        maximum_output_tokens=body.maximum_output_tokens,
        temperature=body.temperature,
        top_p=body.top_p,
        top_k=body.top_k,
        stop_sequences=tuple(body.stop_sequences),
        response_format=body.response_format,
        seed=body.seed,
        explicit_user_confirmed=body.explicit_user_confirmed,
        request_id=body.request_id,
    )
    try:
        resp = gw.generate(req)
    except ProviderError as err:
        _raise_provider_http(err, req_id)
    return {"response": asdict(resp)}


@providers_router.post("/api/v1/providers/{provider_id}/generate/cancel/{request_id}")
async def cancel_provider_generation(
    provider_id: str,
    request_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    gw = _get_gateway(request)
    cancelled = gw.cancel_request(request_id)
    return {"provider_id": provider_id, "request_id": request_id, "cancelled": cancelled}


@providers_router.get("/api/v1/providers/usage")
async def list_provider_usage(
    request: Request,
    provider_id: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    _auth: AuthenticatedClient = Depends(require_auth),
):
    gw = _get_gateway(request)
    records = gw.list_usage(provider_id=provider_id, limit=limit)
    return {"usage": [asdict(r) for r in records]}
