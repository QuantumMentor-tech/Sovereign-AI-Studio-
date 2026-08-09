"""
Migration governance models — Step 29.
Safe Pydantic models for API responses. No raw SQL, no paths, no secrets.
"""
from __future__ import annotations
from typing import Literal
from pydantic import BaseModel

__all__ = [
    "MigrationPlanState", "SchemaStatusResponse", "MigrationPlanEntry",
    "MigrationPlanResponse",
]

MigrationPlanState = Literal[
    "current", "upgrade-available", "upgrade-blocked", "incompatible", "invalid",
]


class SchemaStatusResponse(BaseModel):
    """Safe schema status — no path, no DB ID, no raw SQL."""
    model_config = {"frozen": True}
    current_schema_version: int
    latest_supported_schema_version: int
    minimum_supported_schema_version: int
    migration_status: str
    pending_migration_count: int
    backup_required: bool
    schema_compatible: bool
    schema_fingerprint_short: str
    last_successful_migration_version: int
    plan_state: MigrationPlanState


class MigrationPlanEntry(BaseModel):
    """Safe metadata about a pending migration. No SQL. No paths."""
    model_config = {"frozen": True}
    version: int
    name: str
    risk_classification: str
    requires_backup: bool
    summary: str


class MigrationPlanResponse(BaseModel):
    """Safe migration plan response."""
    model_config = {"frozen": True}
    plan_state: MigrationPlanState
    current_schema_version: int
    target_schema_version: int
    pending_migrations: list[MigrationPlanEntry]
    backup_required: bool
    auto_apply_allowed: bool
    blocking_reasons: list[str]
