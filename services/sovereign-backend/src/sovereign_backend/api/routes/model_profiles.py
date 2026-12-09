"""
Model profile API endpoints — Step 34.
All endpoints require authentication.
No paths, prompts, or executable names in responses.
"""
from __future__ import annotations
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.errors.models import make_error_envelope
from sovereign_backend.model_profiles.models import (
    ModelFamilyCreate, ModelFamilyResponse,
    ModelVariantResponse, ModelVariantUpdate,
    ProfileCreate, ProfileUpdate, ProfileResponse,
    ProfileCompatibilityResult, MemoryEstimate,
    ProfileRecommendation, ProfileTestResult,
)

__all__ = ["model_profiles_router"]
model_profiles_router = APIRouter()

_ERR_DB = "database_unavailable"
_ERR_NOT_FOUND = "not_found"


def _raise_domain_error(exc: ValueError) -> None:
    code = str(exc)
    if code.endswith("_not_found"):
        status = 404
    elif "revision_conflict" in code:
        status = 409
    else:
        status = 422
    raise HTTPException(status_code=status, detail={"error": code}) from exc


def _require_db(request: Request):
    db = getattr(request.app.state, "db_manager", None)
    if db is None or db.status != "ready":
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(_ERR_DB, "Database not available.",
                                       request_id=req_id).model_dump(),
        )
    return db


def _get_svc(request: Request):
    db = _require_db(request)
    from sovereign_backend.model_profiles.service import ModelProfileService
    return ModelProfileService(db._config.db_path, db._config.busy_timeout_ms)


# ── Model variant ─────────────────────────────────────────────────────────────

@model_profiles_router.get("/api/v1/models/{model_id}/variant",
                            response_model=ModelVariantResponse)
async def get_variant(
    request: Request,
    model_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ModelVariantResponse:
    svc = _get_svc(request)
    return svc.get_or_create_variant(model_id)


@model_profiles_router.put("/api/v1/models/{model_id}/variant",
                            response_model=ModelVariantResponse)
async def update_variant(
    request: Request,
    model_id: str,
    body: ModelVariantUpdate,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ModelVariantResponse:
    try:
        return _get_svc(request).update_variant(model_id, body.quantization, body.family_id)
    except ValueError as exc:
        _raise_domain_error(exc)


# ── Model families ────────────────────────────────────────────────────────────

@model_profiles_router.get("/api/v1/model-families",
                            response_model=list[ModelFamilyResponse])
async def list_families(
    request: Request,
    project_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> list[ModelFamilyResponse]:
    return _get_svc(request).list_families(project_id)


@model_profiles_router.post("/api/v1/model-families",
                             response_model=ModelFamilyResponse)
async def create_family(
    request: Request,
    body: ModelFamilyCreate,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ModelFamilyResponse:
    return _get_svc(request).create_family(body)


@model_profiles_router.get("/api/v1/model-families/{family_id}",
                            response_model=ModelFamilyResponse)
async def get_family(
    request: Request,
    family_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ModelFamilyResponse:
    result = _get_svc(request).get_family(family_id)
    if result is None:
        raise HTTPException(status_code=404, detail={"error": "Family not found"})
    return result


class FamilyPatchBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Optional[str] = None
    description: Optional[str] = None
    architecture_hint: Optional[str] = None


@model_profiles_router.patch("/api/v1/model-families/{family_id}")
async def update_family(
    request: Request,
    family_id: str,
    body: FamilyPatchBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    updates = {k: v for k, v in body.model_dump().items() if v is not None}
    if svc.get_family(family_id) is None:
        raise HTTPException(status_code=404, detail={"error": "family_not_found"})
    svc._repo.update_family(family_id, **updates)
    family = svc.get_family(family_id)
    return family.model_dump() if family else {}


class AssignVariantBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_id: str


@model_profiles_router.post("/api/v1/model-families/{family_id}/assign-variant")
async def assign_variant(
    request: Request,
    family_id: str,
    body: AssignVariantBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    svc = _get_svc(request)
    if svc.get_family(family_id) is None:
        raise HTTPException(status_code=404, detail={"error": "family_not_found"})
    try:
        svc.assign_variant_to_family(body.model_id, family_id)
    except ValueError as exc:
        _raise_domain_error(exc)
    return {"model_id": body.model_id, "family_id": family_id}


# ── Model profiles ────────────────────────────────────────────────────────────

@model_profiles_router.get("/api/v1/models/{model_id}/profiles",
                            response_model=list[ProfileResponse])
async def list_profiles(
    request: Request,
    model_id: str,
    include_archived: bool = False,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> list[ProfileResponse]:
    return _get_svc(request).list_profiles(model_id, include_archived)


@model_profiles_router.post("/api/v1/models/{model_id}/profiles",
                             response_model=ProfileResponse)
async def create_profile(
    request: Request,
    model_id: str,
    body: ProfileCreate,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProfileResponse:
    try:
        return _get_svc(request).create_profile(model_id, body)
    except ValueError as exc:
        _raise_domain_error(exc)


@model_profiles_router.get("/api/v1/model-profiles/{profile_id}",
                            response_model=ProfileResponse)
async def get_profile(
    request: Request,
    profile_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProfileResponse:
    result = _get_svc(request).get_profile(profile_id)
    if result is None:
        raise HTTPException(status_code=404, detail={"error": "Profile not found"})
    return result


@model_profiles_router.patch("/api/v1/model-profiles/{profile_id}",
                              response_model=ProfileResponse)
async def update_profile(
    request: Request,
    profile_id: str,
    body: ProfileUpdate,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProfileResponse:
    try:
        return _get_svc(request).update_profile(profile_id, body)
    except ValueError as exc:
        _raise_domain_error(exc)


class DuplicateBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    new_name: str


@model_profiles_router.post("/api/v1/model-profiles/{profile_id}/duplicate",
                             response_model=ProfileResponse)
async def duplicate_profile(
    request: Request,
    profile_id: str,
    body: DuplicateBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProfileResponse:
    try:
        return _get_svc(request).duplicate_profile(profile_id, body.new_name)
    except ValueError as exc:
        _raise_domain_error(exc)


@model_profiles_router.post("/api/v1/model-profiles/{profile_id}/archive")
async def archive_profile(
    request: Request,
    profile_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        _get_svc(request).archive_profile(profile_id)
        return {"profile_id": profile_id, "status": "archived"}
    except ValueError as exc:
        _raise_domain_error(exc)


@model_profiles_router.post("/api/v1/model-profiles/{profile_id}/restore")
async def restore_profile(
    request: Request,
    profile_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        _get_svc(request).restore_profile(profile_id)
        return {"profile_id": profile_id, "status": "active"}
    except ValueError as exc:
        _raise_domain_error(exc)


class SetDefaultBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_revision: int = 0


@model_profiles_router.post("/api/v1/model-profiles/{profile_id}/set-default")
async def set_default(
    request: Request,
    profile_id: str,
    body: SetDefaultBody,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    try:
        _get_svc(request).set_default(profile_id, body.expected_revision)
        return {"profile_id": profile_id, "is_default": True}
    except ValueError as exc:
        _raise_domain_error(exc)


@model_profiles_router.get("/api/v1/model-profiles/{profile_id}/compatibility",
                            response_model=ProfileCompatibilityResult)
async def get_compatibility(
    request: Request,
    profile_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProfileCompatibilityResult:
    svc = _get_svc(request)
    hw_svc = getattr(request.app.state, "hardware_service", None)
    hw_snapshot = None
    if hw_svc:
        try:
            cached = hw_svc._cache.get()
            if cached:
                hw_snapshot = cached.model_dump()
        except Exception:
            pass
    coord = getattr(request.app.state, "runtime_coordinator", None)
    adapter_states: dict[str, str] = {}
    if coord:
        try:
            adapters = coord.list_adapters()
            adapter_states = {a.adapter_id: a.availability_state for a in adapters}
        except Exception:
            pass
    return svc.evaluate_compatibility(profile_id, hw_snapshot, adapter_states)


# ── Recommendations ───────────────────────────────────────────────────────────

@model_profiles_router.get("/api/v1/models/{model_id}/memory-estimate",
                            response_model=MemoryEstimate)
async def get_memory_estimate(
    request: Request,
    model_id: str,
    context_size: int = Query(default=2048, ge=256, le=131072),
    _auth: AuthenticatedClient = Depends(require_auth),
) -> MemoryEstimate:
    return _get_svc(request).estimate_memory(model_id, context_size)


@model_profiles_router.post("/api/v1/models/{model_id}/profile-recommendations",
                             response_model=ProfileRecommendation)
async def generate_recommendations(
    request: Request,
    model_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ProfileRecommendation:
    svc = _get_svc(request)
    hw_svc = getattr(request.app.state, "hardware_service", None)
    hw_snapshot = None
    if hw_svc:
        try:
            cached = hw_svc._cache.get()
            if cached:
                hw_snapshot = cached.model_dump()
        except Exception:
            pass
    return svc.generate_recommendation(model_id, hw_snapshot)


# ── Profile test ──────────────────────────────────────────────────────────────

@model_profiles_router.post("/api/v1/model-profiles/{profile_id}/test")
async def test_profile_endpoint(
    request: Request,
    profile_id: str,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> dict:
    """Submit a profile test job through the job system."""
    db = _require_db(request)
    job_manager = getattr(request.app.state, "job_manager", None)

    if job_manager is None:
        raise HTTPException(status_code=503, detail={"error": "Job manager unavailable"})

    try:
        job = job_manager.submit(
            client_request_id=f"profile-test-{uuid.uuid4()}",
            task_type="models.test-profile",
            task_version="1.0",
            parameters={
                "profile_id": profile_id,
                "db_path": str(db._config.db_path),
            },
        )
        return {"job_id": job["job_id"], "profile_id": profile_id, "status": "queued"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail={"error": str(exc)})
