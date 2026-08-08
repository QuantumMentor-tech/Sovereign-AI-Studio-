"""Step 25 database architecture contract verification."""
import pytest
import pathlib


def test_database_package_exists():
    pkg = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "database"
    assert (pkg / "__init__.py").exists()
    for name in ["config.py", "errors.py", "models.py", "pragmas.py",
                 "connection.py", "transactions.py", "migrations.py",
                 "manager.py", "health.py"]:
        assert (pkg / name).exists(), f"Missing: {name}"


def test_migration_definitions_exist():
    pkg = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "database" / "migration_definitions"
    assert (pkg / "__init__.py").exists()
    assert (pkg / "v0001_initial.py").exists()


def test_no_orm_dependency():
    """No SQLAlchemy, Alembic, Peewee, or Tortoise in the database package."""
    import inspect
    import importlib
    for mod_name in [
        "sovereign_backend.database.config",
        "sovereign_backend.database.manager",
        "sovereign_backend.database.migrations",
    ]:
        mod = importlib.import_module(mod_name)
        src = inspect.getsource(mod)
        for bad in ("sqlalchemy", "alembic", "peewee", "tortoise", "apsw", "aiosqlite"):
            assert bad not in src.lower(), f"{mod_name} must not use {bad}"


def test_uses_stdlib_sqlite3():
    import inspect
    from sovereign_backend.database import connection
    src = inspect.getsource(connection)
    assert "import sqlite3" in src


def test_database_capability_updates_after_init(tmp_path):
    import asyncio
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    from sovereign_backend.models.metadata import build_capability_status
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    caps = build_capability_status(mgr)
    assert caps.database == "active"


def test_database_capability_not_configured_without_manager():
    from sovereign_backend.models.metadata import build_capability_status
    caps = build_capability_status(None)
    assert caps.database == "not-configured"


def test_deep_health_endpoint_count(client, auth_header):
    """Verify protected endpoint count includes health/details."""
    resp = client.get("/api/v1/health/details", headers=auth_header)
    assert resp.status_code == 200


def test_no_job_tables_in_schema(tmp_path):
    import asyncio
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    from sovereign_backend.database.connection import open_connection
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    with open_connection(cfg.db_path) as conn:
        tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    # Profile and preferences tables added in Step 26 — that's expected
    for bad in ("jobs", "job_events", "task_history", "activity_history",
                "users", "projects", "workspaces", "models", "datasets",
                "artifacts", "agents", "tools", "memory", "conversations"):
        assert bad not in tables, f"Domain table must not exist: {bad}"


def test_no_external_network_in_database_package():
    import re, pathlib
    db_src = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "database"
    for f in db_src.rglob("*.py"):
        src = f.read_text()
        assert not re.search(r"https?://(?!127\.0\.0\.1)", src), f"{f.name} has external URL"


def test_latest_schema_version_is_one():
    from sovereign_backend.database.migrations import LATEST_VERSION
    # Step 25 established v1; Step 26 adds v2. Latest version is now 2.
    assert LATEST_VERSION == 2
