"""Step 30 backup and recovery contract verification."""
import pathlib
import pytest

BASE = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"
BACKUP_DIR = BASE / "backup"
API_ROUTES = BASE / "api" / "routes"
DB_DIR = BASE / "database"
SCRIPTS = pathlib.Path(__file__).parent.parent / "scripts"


def test_migration_v6_exists():
    assert (DB_DIR / "migration_definitions" / "v0006_backup_recovery_history.py").exists()


def test_backup_package_exists():
    assert (BACKUP_DIR / "__init__.py").exists()


def test_backup_models_exists():
    assert (BACKUP_DIR / "models.py").exists()


def test_backup_manifest_exists():
    assert (BACKUP_DIR / "manifest.py").exists()


def test_backup_checksums_exists():
    assert (BACKUP_DIR / "checksums.py").exists()


def test_archive_safety_exists():
    assert (BACKUP_DIR / "archive_safety.py").exists()


def test_full_backup_exists():
    assert (BACKUP_DIR / "full_backup.py").exists()


def test_portable_export_exists():
    assert (BACKUP_DIR / "portable_export.py").exists()


def test_import_plan_exists():
    assert (BACKUP_DIR / "import_plan.py").exists()


def test_import_service_exists():
    assert (BACKUP_DIR / "import_service.py").exists()


def test_restore_validation_exists():
    assert (BACKUP_DIR / "restore_validation.py").exists()


def test_restore_service_exists():
    assert (BACKUP_DIR / "restore_service.py").exists()


def test_recovery_history_exists():
    assert (BACKUP_DIR / "recovery_history.py").exists()


def test_maintenance_exists():
    assert (BACKUP_DIR / "maintenance.py").exists()


def test_backup_recovery_route_exists():
    assert (API_ROUTES / "backup_recovery.py").exists()


def test_verify_script_exists():
    assert (SCRIPTS / "verify_schema_compatibility.py").exists()


def test_latest_version_is_6():
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert LATEST_VERSION == 18  # updated in Step 46


def test_all_migrations_has_6():
    from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
    assert len(ALL_MIGRATIONS) == 18  # updated in Step 46


def test_migration_v6_version():
    from sovereign_backend.database.migration_definitions.v0006_backup_recovery_history import MIGRATION_V0006
    assert MIGRATION_V0006.version == 6


def test_backup_format_constant():
    from sovereign_backend.backup.manifest import BACKUP_FORMAT, BACKUP_FORMAT_VERSION
    assert BACKUP_FORMAT == "sovereign-full-backup"
    assert BACKUP_FORMAT_VERSION == "1.0"


def test_export_format_constant():
    from sovereign_backend.backup.manifest import EXPORT_FORMAT, EXPORT_FORMAT_VERSION
    assert EXPORT_FORMAT == "sovereign-portable-export"
    assert EXPORT_FORMAT_VERSION == "1.0"


def test_archive_safety_limits():
    from sovereign_backend.backup.archive_safety import (
        BACKUP_REQUIRED_ENTRIES, EXPORT_REQUIRED_ENTRIES,
    )
    assert "manifest.json" in BACKUP_REQUIRED_ENTRIES
    assert "database/sovereign.sqlite3" in BACKUP_REQUIRED_ENTRIES
    assert "checksums.json" in BACKUP_REQUIRED_ENTRIES
    assert "manifest.json" in EXPORT_REQUIRED_ENTRIES


def test_backup_models_importable():
    from sovereign_backend.backup.models import (
        BackupSummary, ExportSummary, ImportPlanSummary,
        RestoreValidationResult, RestoreApplyResult, RecoveryHistoryEntry,
    )
    assert BackupSummary is not None


def test_maintenance_mode_importable():
    from sovereign_backend.backup.maintenance import MaintenanceMode, get_maintenance_mode
    mode = get_maintenance_mode()
    assert not mode.is_active


def test_backup_route_registered(client, auth_header):
    resp = client.get("/api/v1/recovery/history", headers=auth_header)
    assert resp.status_code == 503  # DB not configured — not 404


def test_no_path_in_backup_models():
    import inspect
    from sovereign_backend.backup import models
    src = inspect.getsource(models)
    assert "output_path" not in src or "output_path: str  # Trusted" in src


def test_backup_summary_has_no_path_fields():
    from sovereign_backend.backup.models import BackupSummary
    fields = set(BackupSummary.model_fields.keys())
    assert "output_path" not in fields
    assert "db_path" not in fields
    assert "source_path" not in fields


def test_cli_has_backup_commands():
    from sovereign_backend.cli import (
        _cmd_backup_create, _cmd_backup_validate,
        _cmd_export_create, _cmd_import_plan,
        _cmd_recovery_validate, _cmd_recovery_restore, _cmd_recovery_history,
    )
    assert callable(_cmd_backup_create)
    assert callable(_cmd_recovery_restore)
