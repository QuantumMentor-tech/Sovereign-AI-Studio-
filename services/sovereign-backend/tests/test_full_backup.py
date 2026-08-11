"""Full backup service tests — Step 30."""
import asyncio
import json
import zipfile
import pytest
from pathlib import Path
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.backup.full_backup import FullBackupService, BackupError


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_backup_creates_valid_archive(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovbackup"
    summary = svc.create_backup(out)
    assert out.exists()
    assert summary.status == "completed"
    assert summary.backup_id
    assert summary.database_schema_version == 8  # updated in Step 33  # updated in Step 32
    assert summary.archive_size_bytes > 0


@pytest.mark.asyncio
async def test_backup_archive_is_valid_zip(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovbackup"
    svc.create_backup(out)
    with zipfile.ZipFile(out, "r") as zf:
        names = zf.namelist()
    assert "manifest.json" in names
    assert "database/sovereign.sqlite3" in names
    assert "checksums.json" in names


@pytest.mark.asyncio
async def test_backup_manifest_has_correct_fields(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovbackup"
    svc.create_backup(out)
    with zipfile.ZipFile(out, "r") as zf:
        manifest = json.loads(zf.read("manifest.json"))
    assert manifest["format"] == "sovereign-full-backup"
    assert manifest["database_schema_version"] == 8  # updated in Step 32
    assert "database_checksum" in manifest
    assert "path" not in json.dumps(manifest).lower()


@pytest.mark.asyncio
async def test_backup_checksum_in_archive(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovbackup"
    svc.create_backup(out)
    with zipfile.ZipFile(out, "r") as zf:
        checksums = json.loads(zf.read("checksums.json"))
    assert "database_checksum" in checksums
    assert "manifest_checksum" in checksums


@pytest.mark.asyncio
async def test_backup_validate_valid(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovbackup"
    svc.create_backup(out)
    result = svc.validate_backup(out)
    assert result.valid is True
    assert result.database_schema_version == 8  # updated in Step 33  # updated in Step 32
    assert result.migration_compatible is True


@pytest.mark.asyncio
async def test_backup_validate_corrupt(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "corrupt.sovbackup"
    out.write_bytes(b"not a zip file")
    result = svc.validate_backup(out)
    assert result.valid is False
    assert result.error_code


@pytest.mark.asyncio
async def test_backup_no_overwrite_without_confirm(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovbackup"
    svc.create_backup(out)
    with pytest.raises(BackupError) as exc:
        svc.create_backup(out, overwrite_confirmed=False)
    assert "exists" in exc.value.code


@pytest.mark.asyncio
async def test_backup_overwrite_with_confirm(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovbackup"
    svc.create_backup(out)
    size1 = out.stat().st_size
    summary2 = svc.create_backup(out, overwrite_confirmed=True)
    assert out.exists()
    assert summary2.status == "completed"


@pytest.mark.asyncio
async def test_backup_no_temp_files_remain(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovbackup"
    before = set(tmp_path.iterdir())
    svc.create_backup(out)
    after = set(tmp_path.iterdir())
    new_files = after - before
    # Only the output file should be new (no .staged or .tmp files)
    assert all(f.suffix in (".sovbackup",) for f in new_files), \
        f"Unexpected temp files: {new_files}"


@pytest.mark.asyncio
async def test_backup_records_history(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovbackup"
    summary = svc.create_backup(out)
    from sovereign_backend.backup.recovery_history import RecoveryHistoryManager
    hist = RecoveryHistoryManager(
        ready_db._config.db_path, ready_db._config.busy_timeout_ms
    )
    rows = hist.get_backup_history()
    matched = [r for r in rows if r["backup_id"] == summary.backup_id]
    assert len(matched) == 1
    assert matched[0]["status"] == "completed"
