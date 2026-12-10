"""Migration v10 tests — Step 35."""
import asyncio
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migration_definitions.v0010_prompt_context_sessions import MIGRATION_V0010
from sovereign_backend.database.migrations import LATEST_VERSION


def test_latest_version_is_10():
    assert LATEST_VERSION == 14  # updated in Step 42


def test_all_migrations_has_10_entries():
    assert len(ALL_MIGRATIONS) == 14  # updated in Step 42


def test_v0010_metadata():
    assert MIGRATION_V0010.version == 10
    assert MIGRATION_V0010.name == "prompt-context-session-management"
    assert MIGRATION_V0010.risk_classification == "additive"
    assert MIGRATION_V0010.requires_backup is False


def test_migration_v10_creates_exact_tables(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    with open_connection(cfg.db_path) as conn:
        tables = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
    expected = {
        "sovereign_prompt_templates",
        "sovereign_generation_presets",
        "sovereign_generation_sessions",
        "sovereign_session_messages",
        "sovereign_session_generation_runs",
    }
    assert expected.issubset(tables)
    assert not any("vector" in t or "embedding" in t for t in tables)
