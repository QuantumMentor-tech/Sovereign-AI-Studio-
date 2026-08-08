"""Project and workspace search/filter tests — Step 27."""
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
    p = pr.create("Alpha Project", None)
    pr.create("Beta Project", None)
    wr.create(p.project_id, "Alpha WS", None, "general")
    wr.create(p.project_id, "Beta WS", None, "development")
    return pr, wr, p


@pytest.mark.asyncio
async def test_search_projects_by_name(setup):
    pr, wr, p = setup
    results = pr.list_projects(query="Alpha")
    assert len(results) == 1
    assert results[0].name == "Alpha Project"


@pytest.mark.asyncio
async def test_filter_by_status(setup):
    pr, wr, p = setup
    p2_list = pr.list_projects(status="active")
    assert len(p2_list) == 2


@pytest.mark.asyncio
async def test_search_workspaces_by_name(setup):
    pr, wr, p = setup
    results = wr.list_by_project(p.project_id, query="Alpha")
    assert len(results) == 1
    assert results[0].name == "Alpha WS"


@pytest.mark.asyncio
async def test_limit_honored(setup):
    pr, wr, p = setup
    results = pr.list_projects(limit=1)
    assert len(results) == 1


@pytest.mark.asyncio
async def test_search_case_insensitive(setup):
    pr, wr, p = setup
    results = pr.list_projects(query="alpha")
    assert len(results) == 1
