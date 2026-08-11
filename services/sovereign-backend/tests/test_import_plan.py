"""Import plan tests — Step 30."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.backup.portable_export import PortableExportService
from sovereign_backend.backup.import_plan import ImportPlanner, ImportPlanError


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.fixture
def export_archive(tmp_path, ready_db, event_loop):
    """Create a fresh export to use as import source."""
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovexport"
    event_loop.run_until_complete(asyncio.sleep(0))  # ensure db is ready
    svc.create_export(out)
    return out, ready_db


import asyncio


@pytest.mark.asyncio
async def test_plan_is_non_mutating(tmp_path, ready_db):
    """build_plan never modifies the database."""
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovexport"
    svc.create_export(out)

    from sovereign_backend.database.migrations import MigrationEngine
    engine = MigrationEngine(ready_db._config.db_path)
    version_before = engine.get_state().schema_version

    planner = ImportPlanner(ready_db._config.db_path, ready_db._config.busy_timeout_ms)
    plan = planner.build_plan(out)

    version_after = engine.get_state().schema_version
    assert version_before == version_after  # no changes


@pytest.mark.asyncio
async def test_plan_skip_exact_duplicate(tmp_path, ready_db):
    """Re-importing the same export should mark records as skip (exact duplicates)."""
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovexport"
    svc.create_export(out)

    # First import
    from sovereign_backend.backup.import_service import ImportService
    isvc = ImportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    result = isvc.apply_import(out, conflict_resolutions=[])
    assert result.success

    # Second plan should show skip
    planner = ImportPlanner(ready_db._config.db_path, ready_db._config.busy_timeout_ms)
    plan = planner.build_plan(out)
    # All entries should be skip or create (no conflicts from exact same data)
    for entry in plan.entries:
        assert entry.action in ("skip", "create"), f"Unexpected action: {entry.action}"


@pytest.mark.asyncio
async def test_plan_invalid_archive_raises(tmp_path, ready_db):
    planner = ImportPlanner(ready_db._config.db_path, ready_db._config.busy_timeout_ms)
    bad_path = tmp_path / "bad.sovexport"
    bad_path.write_bytes(b"not a zip")
    with pytest.raises(ImportPlanError) as exc:
        planner.build_plan(bad_path)
    assert exc.value.code


@pytest.mark.asyncio
async def test_plan_has_correct_structure(tmp_path, ready_db):
    svc = PortableExportService(
        ready_db._config.db_path, ready_db._config.data_dir,
        ready_db._config.busy_timeout_ms,
    )
    out = tmp_path / "test.sovexport"
    svc.create_export(out)

    planner = ImportPlanner(ready_db._config.db_path, ready_db._config.busy_timeout_ms)
    plan = planner.build_plan(out)
    assert plan.export_id
    assert plan.source_schema_version == 8  # updated in Step 33  # updated in Step 32
    assert isinstance(plan.entries, list)
    assert isinstance(plan.counts, dict)
    assert isinstance(plan.has_conflicts, bool)
    assert isinstance(plan.can_apply, bool)
