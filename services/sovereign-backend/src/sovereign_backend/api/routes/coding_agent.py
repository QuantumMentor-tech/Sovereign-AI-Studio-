"""
Authenticated FastAPI routes for Step 65: Sovereign Coding Agent.
Never exposes raw shell, raw paths, or raw Git arguments.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from sovereign_backend.agents.coding_agent.models import (
    CodingAgentSettingsUpdate,
    CodingChangeDecisionRequest,
    CodingPlanDecisionRequest,
    CodingPlanUpdateRequest,
    CreateCodingTaskRequest,
    RunCodingTestsRequest,
)
from sovereign_backend.agents.coding_agent.service import CodingAgentService
from sovereign_backend.api.dependencies import require_auth

coding_agent_router = APIRouter(
    prefix="/api/v1/agents/coding",
    tags=["coding-agent"],
    dependencies=[Depends(require_auth)],
)


def _get_service(request: Request) -> CodingAgentService:
    svc = getattr(request.app.state, "coding_agent_service", None)
    if svc is None:
        raise HTTPException(
            status_code=503, detail="Coding Agent service is not available"
        )
    return svc


@coding_agent_router.get("/settings")
def get_coding_settings(request: Request) -> dict[str, object]:
    return _get_service(request).get_settings().model_dump()


@coding_agent_router.put("/settings")
def update_coding_settings(
    request: Request, payload: CodingAgentSettingsUpdate
) -> dict[str, object]:
    return _get_service(request).update_settings(payload).model_dump()


@coding_agent_router.get("/status")
def get_coding_status(request: Request) -> dict[str, object]:
    return _get_service(request).get_status()


@coding_agent_router.post("/enable")
def enable_coding_agent(request: Request) -> dict[str, object]:
    return _get_service(request).enable().model_dump()


@coding_agent_router.post("/disable")
def disable_coding_agent(request: Request) -> dict[str, object]:
    return _get_service(request).disable().model_dump()


@coding_agent_router.post("/tasks")
def create_coding_task(
    request: Request, payload: CreateCodingTaskRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.create_task(payload).model_dump()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@coding_agent_router.get("/tasks")
def list_coding_tasks(
    request: Request, project_id: str | None = None, limit: int = 50
) -> dict[str, object]:
    svc = _get_service(request)
    return {
        "tasks": [
            t.model_dump()
            for t in svc.repo.list_tasks(project_id=project_id, limit=limit)
        ]
    }


@coding_agent_router.get("/tasks/{task_id}")
def get_coding_task(request: Request, task_id: str) -> dict[str, object]:
    svc = _get_service(request)
    task = svc.repo.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Coding task not found")
    return task.model_dump()


@coding_agent_router.post("/tasks/{task_id}/cancel")
def cancel_coding_task(request: Request, task_id: str) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.cancel_task(task_id).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@coding_agent_router.get("/tasks/{task_id}/baseline")
def get_coding_baseline(request: Request, task_id: str) -> dict[str, object]:
    svc = _get_service(request)
    task = svc.repo.get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Coding task not found")
    return {"task_id": task_id, "baseline": task.baseline}


@coding_agent_router.get("/tasks/{task_id}/plan")
def get_coding_plan(request: Request, task_id: str) -> dict[str, object]:
    svc = _get_service(request)
    plan = svc.repo.get_plan(task_id)
    if plan is None:
        raise HTTPException(status_code=404, detail="Coding plan not found")
    return plan.model_dump()


@coding_agent_router.patch("/tasks/{task_id}/plan")
def update_coding_plan(
    request: Request, task_id: str, payload: CodingPlanUpdateRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.update_plan(task_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@coding_agent_router.post("/tasks/{task_id}/plan/approve")
def approve_coding_plan(
    request: Request, task_id: str, payload: CodingPlanDecisionRequest | None = None
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.approve_plan(task_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@coding_agent_router.post("/tasks/{task_id}/plan/reject")
def reject_coding_plan(
    request: Request, task_id: str, payload: CodingPlanDecisionRequest | None = None
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.reject_plan(task_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@coding_agent_router.get("/tasks/{task_id}/changes")
def list_coding_changes(request: Request, task_id: str) -> dict[str, object]:
    svc = _get_service(request)
    return {"changes": [c.model_dump() for c in svc.repo.list_changes(task_id)]}


@coding_agent_router.post("/tasks/{task_id}/changes/{change_id}/approve")
def approve_coding_change(
    request: Request,
    task_id: str,
    change_id: str,
    payload: CodingChangeDecisionRequest | None = None,
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.approve_change(task_id, change_id, payload).model_dump()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@coding_agent_router.post("/tasks/{task_id}/changes/{change_id}/reject")
def reject_coding_change(
    request: Request,
    task_id: str,
    change_id: str,
    payload: CodingChangeDecisionRequest | None = None,
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.reject_change(task_id, change_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@coding_agent_router.get("/tasks/{task_id}/tests")
def list_coding_tests(request: Request, task_id: str) -> dict[str, object]:
    svc = _get_service(request)
    return {
        "test_plan": svc.repo.get_test_plan(task_id),
        "runs": [t.model_dump() for t in svc.repo.list_test_runs(task_id)],
    }


@coding_agent_router.post("/tasks/{task_id}/tests/run")
def run_coding_tests(
    request: Request, task_id: str, payload: RunCodingTestsRequest
) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.run_tests(task_id, payload).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@coding_agent_router.get("/tasks/{task_id}/review")
def get_coding_review(request: Request, task_id: str) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.get_review(task_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@coding_agent_router.get("/tasks/{task_id}/git-proposals")
def list_coding_git_proposals(request: Request, task_id: str) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return {"git_proposals": svc.list_git_proposals(task_id)}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@coding_agent_router.get("/tasks/{task_id}/completion-report")
def get_coding_completion_report(request: Request, task_id: str) -> dict[str, object]:
    svc = _get_service(request)
    try:
        return svc.get_completion_report(task_id).model_dump()
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@coding_agent_router.post("/evaluations/run")
def run_coding_evaluations(request: Request) -> dict[str, object]:
    return _get_service(request).run_evaluation_suite()
