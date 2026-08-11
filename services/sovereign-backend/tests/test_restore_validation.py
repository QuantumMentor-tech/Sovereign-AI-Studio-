"""Restore validation tests — Step 30."""
import json
import zipfile
import pytest
from pathlib import Path
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.backup.full_backup import FullBackupService
from sovereign_backend.backup.restore_validation import RestoreValidator


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_valid_backup_validates(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovbackup"
    svc.create_backup(out)
    validator = RestoreValidator()
    result = validator.validate(out)
    assert result.valid is True
    assert result.migration_compatible is True
    assert result.database_schema_version == 8  # updated in Step 33  # updated in Step 32


@pytest.mark.asyncio
async def test_corrupt_archive_invalid(tmp_path):
    path = tmp_path / "corrupt.sovbackup"
    path.write_bytes(b"BADZIP")
    validator = RestoreValidator()
    result = validator.validate(path)
    assert result.valid is False
    assert result.error_code


@pytest.mark.asyncio
async def test_checksum_mismatch_invalid(tmp_path, ready_db):
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "tampered.sovbackup"
    svc.create_backup(out)
    # Tamper manifest checksum in checksums.json
    with zipfile.ZipFile(out, "r") as zf:
        names = zf.namelist()
        files = {n: zf.read(n) for n in names}
    ck = json.loads(files["checksums.json"])
    ck["manifest_checksum"] = "0" * 64
    files["checksums.json"] = json.dumps(ck).encode()
    out2 = tmp_path / "tampered2.sovbackup"
    with zipfile.ZipFile(out2, "w") as zf2:
        for n, data in files.items():
            zf2.writestr(n, data)
    validator = RestoreValidator()
    result = validator.validate(out2)
    assert result.valid is False
    assert "checksum" in result.error_code


@pytest.mark.asyncio
async def test_future_schema_rejected(tmp_path, ready_db):
    """Backup with future schema version must be rejected."""
    svc = FullBackupService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "future.sovbackup"
    svc.create_backup(out)
    # Tamper manifest to show future schema version
    with zipfile.ZipFile(out, "r") as zf:
        files = {n: zf.read(n) for n in zf.namelist()}
    mf = json.loads(files["manifest.json"])
    mf["database_schema_version"] = 9999
    mf_bytes = json.dumps(mf).encode()
    from sovereign_backend.backup.checksums import sha256_bytes
    ck = json.loads(files["checksums.json"])
    ck["manifest_checksum"] = sha256_bytes(mf_bytes)
    files["manifest.json"] = mf_bytes
    files["checksums.json"] = json.dumps(ck).encode()
    out2 = tmp_path / "future2.sovbackup"
    with zipfile.ZipFile(out2, "w") as zf2:
        for n, data in files.items():
            zf2.writestr(n, data)
    validator = RestoreValidator()
    result = validator.validate(out2)
    assert result.valid is False
    assert "too_new" in result.error_code
