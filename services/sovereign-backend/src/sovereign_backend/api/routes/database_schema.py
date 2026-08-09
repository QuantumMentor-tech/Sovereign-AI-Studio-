"""
Database schema status endpoints — Step 29.
GET /api/v1/database/schema       — read-only schema status
GET /api/v1/database/migrations/plan — read-only migration plan
Authentication required. No mutation. No migration application.
"""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Request
from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.database.migration_models import SchemaStatusResponse, MigrationPlanResponse
from sovereign_backend.errors.models import make_error_envelope

__all__ = ["database_schema_router"]
database_schema_router = APIRouter()
_ERR_DB = "database_unavailable"


def _get_planner(request: Request):
    db_manager = getattr(request.app.state, "db_manager", None)
    if db_manager is None or db_manager.status != "ready":
        req_id = getattr(request.state, "request_id", None)
        raise HTTPException(
            status_code=503,
            detail=make_error_envelope(_ERR_DB, "Database not available.", request_id=req_id).model_dump(),
        )
    from sovereign_backend.database.migration_planner import MigrationPlanner
    return MigrationPlanner(db_manager._config.db_path, db_manager._config.busy_timeout_ms)


@database_schema_router.get("/api/v1/database/schema", response_model=SchemaStatusResponse)
async def get_schema_status(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> SchemaStatusResponse:
    """Read-only schema status. No path. No raw SQL. No migration application."""
    planner = _get_planner(request)
    return planner.build_schema_status()


@database_schema_router.get("/api/v1/database/migrations/plan", response_model=MigrationPlanResponse)
async def get_migration_plan(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> MigrationPlanResponse:
    """Read-only migration plan. No database mutation."""
    planner = _get_planner(request)
    db_manager = request.app.state.db_manager
    auto_apply = getattr(db_manager._config, "auto_apply_migrations", False)
    return planner.build_plan(auto_apply=auto_apply, verified_backup_available=False)
