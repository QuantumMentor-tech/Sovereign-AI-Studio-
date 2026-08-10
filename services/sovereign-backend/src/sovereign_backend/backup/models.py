"""
Backup and recovery safe Pydantic models — Step 30.
No paths. No tokens. No raw SQL.
"""
from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel

__all__ = [
    "BackupKind", "BackupStatus", "RecoveryOperationType", "RecoveryStatus",
    "BackupSummary", "BackupValidationResult", "ExportSummary",
    "ImportPlanEntry", "ImportPlanSummary", "ImportApplyResult",
    "RestoreValidationResult", "RestoreApplyResult", "RecoveryHistoryEntry",
    "BackupCreateRequest", "ExportCreateRequest",
    "ImportPlanRequest", "ImportApplyRequest",
    "RestoreValidateRequest", "RestoreApplyRequest",
]

BackupKind = Literal["full-database"]
BackupStatus = Literal["in-progress", "completed", "failed"]
RecoveryOperationType = Literal["portable-import", "full-restore"]
RecoveryStatus = Literal["in-progress", "completed", "failed", "rolled-back"]
ImportAction = Literal["create", "update", "skip", "conflict", "invalid"]
ConflictResolution = Literal["keep-local", "use-imported", "create-copy", "skip"]


class BackupCreateRequest(BaseModel):
    """Request to create a full backup. output_path provided by main-process only."""
    output_path: str  # Trusted path from Electron main — never from renderer
    overwrite_confirmed: bool = False


class BackupSummary(BaseModel):
    """Safe backup summary — no path."""
    model_config = {"frozen": True}
    backup_id: str
    backup_kind: BackupKind
    format_version: str
    database_schema_version: int
    schema_fingerprint_short: str
    database_size_bytes: int
    archive_size_bytes: int
    created_at: str
    status: BackupStatus


class BackupValidationResult(BaseModel):
    """Result of validating a backup archive."""
    model_config = {"frozen": True}
    valid: bool
    backup_id: Optional[str] = None
    backup_kind: Optional[str] = None
    format_version: Optional[str] = None
    database_schema_version: Optional[int] = None
    schema_fingerprint_short: Optional[str] = None
    created_at: Optional[str] = None
    database_size_bytes: Optional[int] = None
    migration_compatible: Optional[bool] = None
    pending_migration_count: Optional[int] = None
    error_code: Optional[str] = None
    error_detail: Optional[str] = None


class ExportCreateRequest(BaseModel):
    """Request to create a portable export. output_path from main only."""
    output_path: str


class ExportSummary(BaseModel):
    """Safe export summary — no path."""
    model_config = {"frozen": True}
    export_id: str
    format_version: str
    source_schema_version: int
    created_at: str
    record_counts: dict[str, int]
    archive_size_bytes: int


class ImportPlanRequest(BaseModel):
    """Request to plan a portable import. source_path from main only."""
    source_path: str


class ImportPlanEntry(BaseModel):
    """One record in the import plan."""
    model_config = {"frozen": True}
    entity_kind: str
    record_id: str
    action: ImportAction
    display_name: Optional[str] = None
    conflict_fields: list[str] = []
    reason: Optional[str] = None


class ImportPlanSummary(BaseModel):
    """Safe import plan — no path."""
    model_config = {"frozen": True}
    export_id: str
    source_schema_version: int
    source_format_version: str
    created_at: str
    entries: list[ImportPlanEntry]
    counts: dict[str, int]  # action -> count
    has_conflicts: bool
    has_invalid: bool
    can_apply: bool


class ConflictChoice(BaseModel):
    record_id: str
    entity_kind: str
    resolution: ConflictResolution


class ImportApplyRequest(BaseModel):
    """Request to apply import. source_path from main only."""
    source_path: str
    conflict_resolutions: list[ConflictChoice] = []


class ImportApplyResult(BaseModel):
    """Result of applying a portable import."""
    model_config = {"frozen": True}
    success: bool
    operation_id: str
    records_created: int = 0
    records_updated: int = 0
    records_skipped: int = 0
    error_code: Optional[str] = None
    error_detail: Optional[str] = None


class RestoreValidateRequest(BaseModel):
    """Request to validate a full backup for restore. source_path from main only."""
    source_path: str


class RestoreValidationResult(BaseModel):
    """Result of validating a backup before restore."""
    model_config = {"frozen": True}
    valid: bool
    backup_id: Optional[str] = None
    format_version: Optional[str] = None
    database_schema_version: Optional[int] = None
    created_at: Optional[str] = None
    database_size_bytes: Optional[int] = None
    migration_compatible: Optional[bool] = None
    pending_migration_count: Optional[int] = None
    error_code: Optional[str] = None
    error_detail: Optional[str] = None


class RestoreApplyRequest(BaseModel):
    """Request to apply a full restore. source_path from main only."""
    source_path: str
    confirmed: bool = False


class RestoreApplyResult(BaseModel):
    """Result of a restore operation."""
    model_config = {"frozen": True}
    success: bool
    operation_id: str
    safety_backup_created: bool = False
    rolled_back: bool = False
    new_schema_version: Optional[int] = None
    error_code: Optional[str] = None
    error_detail: Optional[str] = None


class RecoveryHistoryEntry(BaseModel):
    """One recovery operation record — no path."""
    model_config = {"frozen": True}
    operation_id: str
    operation_type: RecoveryOperationType
    status: RecoveryStatus
    source_format_version: Optional[str] = None
    source_schema_version: Optional[int] = None
    created_at: str
    completed_at: Optional[str] = None
    failure_code: Optional[str] = None
    rolled_back: bool = False
