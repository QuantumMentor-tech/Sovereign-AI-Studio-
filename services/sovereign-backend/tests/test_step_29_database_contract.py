"""
Step 29 database contract verification.
Confirms all Step 29 files and components are present and correct.
"""
from __future__ import annotations
import pathlib
import pytest


BASE = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"
DB_DIR = BASE / "database"
API_ROUTES = BASE / "api" / "routes"


# ── File existence ───────────────────────────────────────────────────────────

def test_schema_fingerprint_exists():
    assert (DB_DIR / "schema_fingerprint.py").exists()


def test_schema_state_exists():
    assert (DB_DIR / "schema_state.py").exists()


def test_migration_models_exists():
    assert (DB_DIR / "migration_models.py").exists()


def test_migration_planner_exists():
    assert (DB_DIR / "migration_planner.py").exists()


def test_migration_history_exists():
    assert (DB_DIR / "migration_history.py").exists()


def test_migration_preflight_exists():
    assert (DB_DIR / "migration_preflight.py").exists()


def test_migration_runner_exists():
    assert (DB_DIR / "migration_runner.py").exists()


def test_v0005_migration_exists():
    assert (DB_DIR / "migration_definitions" / "v0005_migration_governance.py").exists()


def test_database_schema_route_exists():
    assert (API_ROUTES / "database_schema.py").exists()


# ── Version constants ────────────────────────────────────────────────────────

def test_latest_schema_version_is_5():
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert LATEST_VERSION == 18  # updated in Step 46


def test_minimum_supported_version_is_1():
    from sovereign_backend.database.migrations import MINIMUM_SUPPORTED_VERSION
    assert MINIMUM_SUPPORTED_VERSION == 1


# ── Migration registry ───────────────────────────────────────────────────────

def test_all_migrations_has_9_items():
    from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
    assert len(ALL_MIGRATIONS) == 18  # updated in Step 46


def test_migration_v5_in_registry():
    from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
    versions = [m.version for m in ALL_MIGRATIONS]
    assert 5 in versions


# ── Error codes ──────────────────────────────────────────────────────────────

def test_step_29_error_codes_exported():
    from sovereign_backend.database.errors import (
        ERR_DATABASE_MIGRATION_IN_PROGRESS,
        ERR_DATABASE_MIGRATION_FAILED,
        ERR_DATABASE_MIGRATION_PLAN_INVALID,
        ERR_DATABASE_MIGRATION_BACKUP_REQUIRED,
        ERR_DATABASE_MIGRATION_NOT_PERMITTED,
        ERR_DATABASE_SCHEMA_STATE_INCONSISTENT,
        ERR_DATABASE_SCHEMA_FINGERPRINT_MISMATCH,
    )
    assert ERR_DATABASE_MIGRATION_IN_PROGRESS == "database_migration_in_progress"
    assert ERR_DATABASE_MIGRATION_FAILED == "database_migration_failed"
    assert ERR_DATABASE_MIGRATION_PLAN_INVALID == "database_migration_plan_invalid"
    assert ERR_DATABASE_MIGRATION_BACKUP_REQUIRED == "database_migration_backup_required"
    assert ERR_DATABASE_MIGRATION_NOT_PERMITTED == "database_migration_not_permitted"
    assert ERR_DATABASE_SCHEMA_STATE_INCONSISTENT == "database_schema_state_inconsistent"
    assert ERR_DATABASE_SCHEMA_FINGERPRINT_MISMATCH == "database_schema_fingerprint_mismatch"


# ── API models ───────────────────────────────────────────────────────────────

def test_schema_status_response_model():
    from sovereign_backend.database.migration_models import SchemaStatusResponse
    s = SchemaStatusResponse(
        current_schema_version=5,
        latest_supported_schema_version=5,
        minimum_supported_schema_version=1,
        migration_status="current",
        pending_migration_count=0,
        backup_required=False,
        schema_compatible=True,
        schema_fingerprint_short="abcdef123456",
        last_successful_migration_version=5,
        plan_state="current",
    )
    assert s.current_schema_version == 5
    assert s.schema_compatible is True


def test_migration_plan_response_model():
    from sovereign_backend.database.migration_models import MigrationPlanResponse
    plan = MigrationPlanResponse(
        plan_state="current",
        current_schema_version=5,
        target_schema_version=5,
        pending_migrations=[],
        backup_required=False,
        auto_apply_allowed=False,
        blocking_reasons=[],
    )
    assert plan.plan_state == "current"


# ── Router registration ──────────────────────────────────────────────────────

def test_database_schema_router_imported():
    from sovereign_backend.api.routes.database_schema import database_schema_router
    assert database_schema_router is not None


def test_database_schema_router_registered_in_app(client, auth_header):
    """Schema and plan endpoints return 503 (not 404) when db not configured."""
    resp = client.get("/api/v1/database/schema", headers=auth_header)
    assert resp.status_code != 404

    resp = client.get("/api/v1/database/migrations/plan", headers=auth_header)
    assert resp.status_code != 404


# ── CLI commands ─────────────────────────────────────────────────────────────

def test_cli_has_database_plan_command():
    from sovereign_backend.cli import _cmd_database_plan
    assert callable(_cmd_database_plan)


def test_cli_database_migrate_has_dry_run():
    import inspect
    from sovereign_backend.cli import _cmd_database_migrate
    src = inspect.getsource(_cmd_database_migrate)
    assert "dry_run" in src


# ── Manager integration ──────────────────────────────────────────────────────

def test_manager_has_get_migration_planner():
    from sovereign_backend.database.manager import DatabaseManager
    import inspect
    src = inspect.getsource(DatabaseManager)
    assert "get_migration_planner" in src


def test_manager_has_schema_state():
    from sovereign_backend.database.manager import DatabaseManager
    import inspect
    src = inspect.getsource(DatabaseManager)
    assert "SchemaStateManager" in src
