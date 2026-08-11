"""Portable export service tests — Step 30."""
import json
import zipfile
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.backup.portable_export import PortableExportService


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_export_creates_archive(tmp_path, ready_db):
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovexport"
    summary = svc.create_export(out)
    assert out.exists()
    assert summary.export_id
    assert summary.source_schema_version == 8  # updated in Step 33  # updated in Step 32


@pytest.mark.asyncio
async def test_export_archive_has_required_entries(tmp_path, ready_db):
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovexport"
    svc.create_export(out)
    with zipfile.ZipFile(out, "r") as zf:
        names = set(zf.namelist())
    required = {
        "manifest.json", "checksums.json",
        "data/profile.json", "data/preferences.json", "data/projects.json",
        "data/workspaces.json", "data/selection.json", "data/models.json",
        "data/datasets.json", "data/artifacts.json",
    }
    assert required.issubset(names)


@pytest.mark.asyncio
async def test_export_no_source_paths_in_data(tmp_path, ready_db):
    """Exported data must not contain source_path fields."""
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovexport"
    svc.create_export(out)
    with zipfile.ZipFile(out, "r") as zf:
        for name in zf.namelist():
            if name.startswith("data/"):
                content = zf.read(name).decode("utf-8")
                assert "source_path" not in content.lower(), \
                    f"source_path found in {name}"


@pytest.mark.asyncio
async def test_export_manifest_has_no_path(tmp_path, ready_db):
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovexport"
    svc.create_export(out)
    with zipfile.ZipFile(out, "r") as zf:
        manifest = json.loads(zf.read("manifest.json"))
    serialized = json.dumps(manifest)
    assert "db_path" not in serialized
    assert "data_dir" not in serialized


@pytest.mark.asyncio
async def test_export_checksums_present(tmp_path, ready_db):
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovexport"
    svc.create_export(out)
    with zipfile.ZipFile(out, "r") as zf:
        ck = json.loads(zf.read("checksums.json"))
    assert "manifest_checksum" in ck
    assert "data_checksums" in ck
    assert len(ck["data_checksums"]) > 0


@pytest.mark.asyncio
async def test_export_record_counts_stable(tmp_path, ready_db):
    """Two exports of the same data produce the same record counts."""
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out1 = tmp_path / "test1.sovexport"
    out2 = tmp_path / "test2.sovexport"
    s1 = svc.create_export(out1)
    s2 = svc.create_export(out2)
    assert s1.record_counts == s2.record_counts


@pytest.mark.asyncio
async def test_export_no_temp_files_remain(tmp_path, ready_db):
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovexport"
    before = set(ready_db._config.data_dir.iterdir())
    svc.create_export(out)
    after = set(ready_db._config.data_dir.iterdir())
    new_files = after - before
    assert all(f.suffix in (".sovexport", ".sqlite3", "") or "snap" not in f.name
               for f in new_files), f"Temp files remain: {new_files}"
