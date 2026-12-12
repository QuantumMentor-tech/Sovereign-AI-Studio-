"""Migration v11 tests — Step 36."""
import asyncio
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migration_definitions.v0011_streaming_generation_controls import MIGRATION_V0011
from sovereign_backend.database.migrations import LATEST_VERSION


def test_latest_version_is_11():
    assert LATEST_VERSION == 23  # updated in Step 51


def test_all_migrations_has_11_entries():
    assert len(ALL_MIGRATIONS) == 23  # updated in Step 51


def test_v0011_metadata():
    assert MIGRATION_V0011.version == 11
    assert MIGRATION_V0011.name == "streaming-generation-controls"
    assert MIGRATION_V0011.risk_classification == "additive"
    assert MIGRATION_V0011.requires_backup is False


def test_migration_v11_creates_metadata_table_without_delta_text(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    with open_connection(cfg.db_path) as conn:
        cols = {
            r[1]
            for r in conn.execute("PRAGMA table_info(sovereign_generation_stream_metadata)").fetchall()
        }
    assert {
        "generation_run_id",
        "latest_sequence",
        "time_to_first_token_ms",
        "tokens_per_second",
        "generated_token_count",
        "output_character_count",
        "stream_status",
    }.issubset(cols)
    assert "assembled_text" not in cols
    assert "text_delta" not in cols
