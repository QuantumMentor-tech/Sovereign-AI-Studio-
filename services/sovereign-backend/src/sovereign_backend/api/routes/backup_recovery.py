"""
Backup and recovery API endpoints — Step 30.
All endpoints require authentication.
Input paths come from Electron main only — never from renderer.
Responses never echo paths.
"""
from __future__ import annotations
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, Request

from sovereign_backend.api.dependencies import AuthenticatedClient, require_auth
from sovereign_backend.backup.models import (
    BackupCreateRequest, BackupSummary, BackupValidationResult,
    ExportCreateRequest, ExportSummary,
    ImportPlanRequest, ImportPlanSummary,
    ImportApplyRequest, ImportApplyResult,
    RestoreValidateRequest, RestoreValidationResult,
    RestoreApplyRequest, RestoreApplyResult,
    RecoveryHistoryEntry,
)
from sovereign_backend.errors.models import make_error_envelope

__all__ = ["backup_recovery_router"]
backup_recovery_router = APIRouter()

_ERR_DB = "database_unavailable"
_ERR_NO_BACKUP_SVC = "backup_service_unavailable"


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


def _get_backup_svc(request: Request):
    db = _require_db(request)
    from sovereign_backend.backup.full_backup import FullBackupService
    return FullBackupService(
        db._config.db_path, db._config.data_dir, db._config.busy_timeout_ms
    )


def _get_export_svc(request: Request):
    db = _require_db(request)
    from sovereign_backend.backup.portable_export import PortableExportService
    return PortableExportService(
        db._config.db_path, db._config.data_dir, db._config.busy_timeout_ms
    )


def _get_import_planner(request: Request):
    db = _require_db(request)
    from sovereign_backend.backup.import_plan import ImportPlanner
    return ImportPlanner(db._config.db_path, db._config.busy_timeout_ms)


def _get_import_svc(request: Request):
    db = _require_db(request)
    from sovereign_backend.backup.import_service import ImportService
    return ImportService(
        db._config.db_path, db._config.data_dir, db._config.busy_timeout_ms
    )


def _get_restore_validator(request: Request):
    _require_db(request)
    from sovereign_backend.backup.restore_validation import RestoreValidator
    return RestoreValidator()


def _get_restore_svc(request: Request):
    db = _require_db(request)
    from sovereign_backend.backup.restore_service import RestoreService
    return RestoreService(
        db._config.db_path, db._config.data_dir, db._config.busy_timeout_ms
    )


def _get_history_mgr(request: Request):
    db = _require_db(request)
    from sovereign_backend.backup.recovery_history import RecoveryHistoryManager
    return RecoveryHistoryManager(db._config.db_path, db._config.busy_timeout_ms)


# ── Backup endpoints ─────────────────────────────────────────────────────────

@backup_recovery_router.post("/api/v1/backups/create", response_model=BackupSummary)
async def create_backup(
    request: Request,
    body: BackupCreateRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> BackupSummary:
    """Create a full database backup. output_path from Electron main only."""
    svc = _get_backup_svc(request)
    from sovereign_backend.backup.full_backup import BackupError
    try:
        return svc.create_backup(
            output_path=Path(body.output_path),
            overwrite_confirmed=body.overwrite_confirmed,
        )
    except BackupError as exc:
        raise HTTPException(status_code=422, detail={
            "error": {"code": exc.code, "message": exc.safe_message}
        })


@backup_recovery_router.post("/api/v1/backups/validate", response_model=BackupValidationResult)
async def validate_backup(
    request: Request,
    body: RestoreValidateRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> BackupValidationResult:
    """Validate a backup archive. Read-only."""
    svc = _get_backup_svc(request)
    return svc.validate_backup(Path(body.source_path))


# ── Export endpoints ─────────────────────────────────────────────────────────

@backup_recovery_router.post("/api/v1/exports/create", response_model=ExportSummary)
async def create_export(
    request: Request,
    body: ExportCreateRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ExportSummary:
    """Create a portable export archive."""
    svc = _get_export_svc(request)
    from sovereign_backend.backup.portable_export import ExportError
    try:
        return svc.create_export(Path(body.output_path))
    except ExportError as exc:
        raise HTTPException(status_code=422, detail={
            "error": {"code": exc.code, "message": exc.safe_message}
        })


# ── Import endpoints ─────────────────────────────────────────────────────────

@backup_recovery_router.post("/api/v1/imports/plan", response_model=ImportPlanSummary)
async def plan_import(
    request: Request,
    body: ImportPlanRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ImportPlanSummary:
    """Build import plan. Read-only."""
    planner = _get_import_planner(request)
    from sovereign_backend.backup.import_plan import ImportPlanError
    try:
        return planner.build_plan(Path(body.source_path))
    except ImportPlanError as exc:
        raise HTTPException(status_code=422, detail={
            "error": {"code": exc.code, "message": exc.safe_message}
        })


@backup_recovery_router.post("/api/v1/imports/apply", response_model=ImportApplyResult)
async def apply_import(
    request: Request,
    body: ImportApplyRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> ImportApplyResult:
    """Apply a portable import transactionally."""
    svc = _get_import_svc(request)
    return svc.apply_import(
        Path(body.source_path),
        body.conflict_resolutions,
    )


# ── Recovery / restore endpoints ─────────────────────────────────────────────

@backup_recovery_router.post("/api/v1/recovery/restore/validate", response_model=RestoreValidationResult)
async def validate_restore(
    request: Request,
    body: RestoreValidateRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> RestoreValidationResult:
    """Validate a backup archive for restore. Read-only."""
    validator = _get_restore_validator(request)
    return validator.validate(Path(body.source_path))


@backup_recovery_router.post("/api/v1/recovery/restore/apply", response_model=RestoreApplyResult)
async def apply_restore(
    request: Request,
    body: RestoreApplyRequest,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> RestoreApplyResult:
    """Apply full restore with safety backup and atomic swap."""
    svc = _get_restore_svc(request)
    return svc.apply_restore(
        Path(body.source_path),
        confirmed=body.confirmed,
    )


# ── History endpoint ──────────────────────────────────────────────────────────

@backup_recovery_router.get("/api/v1/recovery/history", response_model=list[RecoveryHistoryEntry])
async def get_recovery_history(
    request: Request,
    _auth: AuthenticatedClient = Depends(require_auth),
) -> list[RecoveryHistoryEntry]:
    """Get recovery operation history. No paths returned."""
    hist = _get_history_mgr(request)
    rows = hist.get_recovery_history(limit=20)
    result = []
    for row in rows:
        result.append(RecoveryHistoryEntry(
            operation_id=row["operation_id"],
            operation_type=row["operation_type"],
            status=row["status"],
            source_format_version=row.get("source_format_version"),
            source_schema_version=row.get("source_schema_version"),
            created_at=row["created_at"],
            completed_at=row.get("completed_at"),
            failure_code=row.get("failure_code"),
            rolled_back=bool(row.get("rolled_back", 0)),
        ))
    return result
