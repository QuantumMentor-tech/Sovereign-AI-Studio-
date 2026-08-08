"""Workspace repository tests — Step 27."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.repository import ProjectRepository
from sovereign_backend.workspaces.repository import WorkspaceRepository


@pytest.fixture
async def setup(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    wr = WorkspaceRepository(cfg.db_path)
    p = pr.create("Test Project", None)
    return pr, wr, p


@pytest.mark.asyncio
async def test_create_workspace(setup):
    pr, wr, p = setup
    w = wr.create(p.project_id, "Main WS", "A workspace", "general")
    assert w.workspace_id is not None
    assert w.name == "Main WS"
    assert w.status == "active"
    assert w.revision == 1
    assert w.project_id == p.project_id


@pytest.mark.asyncio
async def test_update_workspace(setup):
    pr, wr, p = setup
    w = wr.create(p.project_id, "WS", None, "general")
    updated = wr.update(w.workspace_id, "Updated WS", None, 1)
    assert updated is not None
    assert updated.name == "Updated WS"
    assert updated.revision == 2


@pytest.mark.asyncio
async def test_archive_workspace(setup):
    pr, wr, p = setup
    w = wr.create(p.project_id, "WS", None, "general")
    archived = wr.archive(w.workspace_id, 1)
    assert archived.status == "archived"


@pytest.mark.asyncio
async def test_restore_workspace(setup):
    pr, wr, p = setup
    w = wr.create(p.project_id, "WS", None, "general")
    wr.archive(w.workspace_id, 1)
    w2 = wr.get(w.workspace_id)
    restored = wr.restore(w.workspace_id, w2.revision)
    assert restored is not None
    assert restored.status == "active"


@pytest.mark.asyncio
async def test_list_by_project(setup):
    pr, wr, p = setup
    wr.create(p.project_id, "WS1", None, "general")
    wr.create(p.project_id, "WS2", None, "development")
    result = wr.list_by_project(p.project_id)
    assert len(result) == 2


@pytest.mark.asyncio
async def test_selection_defaults_to_null(setup):
    pr, wr, p = setup
    sel = wr.get_selection()
    assert sel.active_project_id is None
    assert sel.active_workspace_id is None


@pytest.mark.asyncio
async def test_set_selection(setup):
    pr, wr, p = setup
    w = wr.create(p.project_id, "WS", None, "general")
    sel = wr.set_selection(p.project_id, w.workspace_id, 1)
    assert sel is not None
    assert sel.active_project_id == p.project_id
    assert sel.active_workspace_id == w.workspace_id
