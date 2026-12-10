"""
Migration v12 tests — Step 37.
"""
from __future__ import annotations
import sqlite3
import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions.v0012_model_benchmarking import (
    MIGRATION_V0012,
    VERSION,
    NAME,
)


def test_migration_v12_metadata():
    assert VERSION == 12
    assert NAME == "model-benchmarking-resource-estimation"
    assert MIGRATION_V0012.version == 12


@pytest.mark.asyncio
async def test_migration_v12_creates_tables_without_output_table(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    conn = sqlite3.connect(str(mgr._config.db_path))
    try:
        tables = {
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        assert "sovereign_benchmark_runs" in tables
        assert "sovereign_benchmark_results" in tables
        assert "sovereign_resource_calibrations" in tables
        # No generated-output table
        assert not any("benchmark_output" in t for t in tables)

        ver = conn.execute(
            "SELECT MAX(version) FROM sovereign_schema_migrations"
        ).fetchone()[0]
        assert ver == 15  # updated in Step 43
    finally:
        conn.close()
