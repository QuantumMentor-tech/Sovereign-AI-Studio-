"""Foreign key enforcement tests — Step 27."""
import pytest
import sqlite3
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.connection import open_connection


@pytest.mark.asyncio
async def test_foreign_key_rejects_invalid_project(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    with open_connection(cfg.db_path) as conn:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("BEGIN")
            conn.execute(
                "INSERT INTO sovereign_workspaces "
                "(workspace_id, project_id, name, workspace_type, status, revision, created_at, updated_at) "
                "VALUES ('ws-1', 'nonexistent-project', 'WS', 'general', 'active', 1, '2026-01-01', '2026-01-01')"
            )
            conn.execute("COMMIT")


@pytest.mark.asyncio
async def test_workspace_belongs_to_project(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    from sovereign_backend.projects.repository import ProjectRepository
    from sovereign_backend.workspaces.repository import WorkspaceRepository
    pr = ProjectRepository(cfg.db_path)
    wr = WorkspaceRepository(cfg.db_path)
    p = pr.create("Project", None)
    w = wr.create(p.project_id, "WS", None, "general")
    assert w.project_id == p.project_id
