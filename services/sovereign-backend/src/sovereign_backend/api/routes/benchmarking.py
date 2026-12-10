"""
Model Benchmarking and Resource Estimation API endpoints — Step 37.
All endpoints require Bearer authentication.
Never accepts user prompts, scripts, or hardware IDs. Never returns model paths or PIDs.
"""
from __future__ import annotations
from dataclasses import asdict
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.benchmarking.models import (
    BENCHMARK_DEFINITION_VERSION,
    bucket_logical_cores,
    bucket_total_memory_bytes,
)
from sovereign_backend.benchmarking.service import BenchmarkService
from sovereign_backend.benchmarking.suites import get_suite
from sovereign_backend.errors.models import make_error_envelope

__all__ = ["benchmarking_router"]
benchmarking_router = APIRouter()


class StartBenchmarkRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    suite: Literal["quick", "standard", "extended"] = "quick"


class CompareBenchmarksRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    benchmark_run_ids: list[str] = Field(min_length=2, max_length=10)
    allow_variant_comparison: bool = False


def _get_service(request: Request) -> BenchmarkService:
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
    return BenchmarkService(db._config.db_path, busy_timeout_ms=db._config.busy_timeout_ms)


def _serialize_run(run) -> dict:
    return asdict(run)


def _serialize_result(res) -> dict:
    d = asdict(res)
    d["warning_codes"] = list(res.warning_codes)
    return d


def _serialize_calibration(cal) -> dict:
    return asdict(cal)


@benchmarking_router.get("/api/v1/benchmark-suites")
async def list_benchmark_suites(
    _auth: AuthenticatedClient = Depends(require_auth),
):
    from sovereign_backend.benchmarking.suites import list_suites
    suites = list_suites()
    return {
        "suites": [
            {
                "suite_id": s.suite_id,
                "display_name": s.display_name,
                "description": s.description,
                "definition_version": s.definition_version,
                "warmup_runs": s.warmup_runs,
                "measured_runs": s.measured_runs,
                "max_new_tokens": s.max_new_tokens,
                "max_total_duration_seconds": s.max_total_duration_seconds,
                "prompt_count": len(s.prompts),
            }
            for s in suites
        ]
    }


@benchmarking_router.post("/api/v1/model-profiles/{profile_id}/benchmarks")
async def start_profile_benchmark(
    profile_id: str,
    body: StartBenchmarkRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    db = request.app.state.db_manager

    from sovereign_backend.model_profiles.service import ModelProfileService
    profile_svc = ModelProfileService(db._config.db_path, busy_timeout_ms=db._config.busy_timeout_ms)
    profile = profile_svc.get_profile(profile_id)
    if profile is None:
        raise HTTPException(
            status_code=404,
            detail=make_error_envelope("not_found", "Model profile not found.", request_id=req_id).model_dump(),
        )
    if profile.status == "archived":
        raise HTTPException(
            status_code=409,
            detail=make_error_envelope("profile_archived", "Cannot benchmark an archived profile.", request_id=req_id).model_dump(),
        )

    if svc.repository.count_active_runs() >= 1:
        raise HTTPException(
            status_code=409,
            detail=make_error_envelope(
                "benchmark_already_running",
                "Another benchmark run is currently active.",
                request_id=req_id,
            ).model_dump(),
        )

    suite = get_suite(body.suite)
    variant = profile_svc._repo.get_variant(profile.model_id)
    variant_id = variant.get("variant_id") if isinstance(variant, dict) else getattr(variant, "variant_id", None)
    tier = None
    core_bucket = None
    mem_bucket = None
    try:
        from sovereign_backend.hardware.service import HardwareService
        hw = HardwareService(db._config.db_path).get_latest_snapshot()
        if hw is not None:
            tier = getattr(hw, "resource_tier", None)
            core_bucket = bucket_logical_cores(getattr(hw, "logical_cores", None))
            mem_bucket = bucket_total_memory_bytes(getattr(hw, "total_memory_bytes", None))
    except Exception:
        pass

    run = svc.repository.create_run(
        model_id=profile.model_id,
        model_variant_id=variant_id,
        model_profile_id=profile.profile_id,
        runtime_adapter_id=profile.runtime_adapter_id,
        benchmark_suite=suite.suite_id,
        benchmark_definition_version=BENCHMARK_DEFINITION_VERSION,
        state="queued",
        profile_revision=profile.revision,
        resource_tier=tier,
        logical_core_bucket=core_bucket,
        memory_bucket=mem_bucket,
        compute_backend_hint=profile.compute_mode,
    )

    job_id = None
    job_manager = getattr(request.app.state, "job_manager", None)
    if job_manager is not None:
        job = await job_manager.submit_job(
            task_type="models.benchmark-profile",
            task_version="1.0",
            parameters={
                "profile_id": profile_id,
                "suite": suite.suite_id,
                "db_path": str(db._config.db_path),
                "benchmark_run_id": run.benchmark_run_id,
            },
        )
        job_id = job.job_id

    return {
        "benchmark_run": _serialize_run(run),
        "job_id": job_id,
    }


@benchmarking_router.get("/api/v1/benchmarks")
async def list_benchmarks(
    request: Request,
    model_id: Optional[str] = Query(default=None),
    model_profile_id: Optional[str] = Query(default=None),
    benchmark_suite: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    runtime_adapter_id: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _auth: AuthenticatedClient = Depends(require_auth),
):
    svc = _get_service(request)
    runs = svc.list_runs(
        model_id=model_id,
        model_profile_id=model_profile_id,
        benchmark_suite=benchmark_suite,
        state=state,
        runtime_adapter_id=runtime_adapter_id,
        limit=limit,
        offset=offset,
    )
    return {
        "runs": [_serialize_run(r) for r in runs],
        "count": len(runs),
    }


@benchmarking_router.get("/api/v1/benchmarks/{benchmark_run_id}")
async def get_benchmark(
    benchmark_run_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    found = svc.get_run_with_results(benchmark_run_id)
    if found is None:
        raise HTTPException(
            status_code=404,
            detail=make_error_envelope("not_found", "Benchmark run not found.", request_id=req_id).model_dump(),
        )
    run, results = found
    return {
        "benchmark_run": _serialize_run(run),
        "results": [_serialize_result(r) for r in results],
    }


@benchmarking_router.post("/api/v1/benchmarks/{benchmark_run_id}/cancel")
async def cancel_benchmark(
    benchmark_run_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    run = svc.cancel_run(benchmark_run_id)
    if run is None:
        raise HTTPException(
            status_code=404,
            detail=make_error_envelope("not_found", "Benchmark run not found.", request_id=req_id).model_dump(),
        )
    return {"benchmark_run": _serialize_run(run)}


@benchmarking_router.get("/api/v1/model-profiles/{profile_id}/benchmark-summary")
async def get_profile_benchmark_summary(
    profile_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    svc = _get_service(request)
    summary = svc.get_profile_summary(profile_id)
    return {
        "model_profile_id": summary.model_profile_id,
        "total_runs": summary.total_runs,
        "completed_runs": summary.completed_runs,
        "latest_run": _serialize_run(summary.latest_run) if summary.latest_run else None,
        "latest_results": [_serialize_result(r) for r in summary.latest_results],
        "latest_calibration": _serialize_calibration(summary.latest_calibration) if summary.latest_calibration else None,
        "recommendations": [asdict(rec) for rec in summary.recommendations],
    }


@benchmarking_router.get("/api/v1/model-profiles/{profile_id}/resource-calibrations")
async def list_profile_calibrations(
    profile_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    svc = _get_service(request)
    cals = svc.list_calibrations(profile_id)
    return {
        "model_profile_id": profile_id,
        "calibrations": [_serialize_calibration(c) for c in cals],
    }


@benchmarking_router.post("/api/v1/model-profiles/{profile_id}/resource-estimate/refresh")
async def refresh_profile_resource_estimate(
    profile_id: str,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    req_id = getattr(request.state, "request_id", None)
    svc = _get_service(request)
    est = svc.refresh_resource_estimate(profile_id)
    if est is None:
        raise HTTPException(
            status_code=404,
            detail=make_error_envelope("not_found", "Model profile not found.", request_id=req_id).model_dump(),
        )
    return est


@benchmarking_router.post("/api/v1/benchmarks/compare")
async def compare_benchmarks(
    body: CompareBenchmarksRequest,
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
):
    svc = _get_service(request)
    comparison = svc.compare_runs(
        body.benchmark_run_ids,
        allow_variant_comparison=body.allow_variant_comparison,
    )
    return {
        "eligible": comparison.eligible,
        "reason": comparison.reason,
        "items": [
            {
                "benchmark_run_id": item.benchmark_run_id,
                "model_id": item.model_id,
                "model_profile_id": item.model_profile_id,
                "runtime_adapter_id": item.runtime_adapter_id,
                "benchmark_suite": item.benchmark_suite,
                "benchmark_definition_version": item.benchmark_definition_version,
                "started_at": item.started_at,
                "metrics": {k: _serialize_result(v) for k, v in item.metrics.items()},
            }
            for item in comparison.items
        ],
    }
