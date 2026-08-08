"""Project service tests — Step 27."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.service import ProjectService
from sovereign_backend.projects.models import ProjectCreateRequest, ProjectUpdateRequest


@pytest.fixture
async def svc(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return ProjectService(cfg.db_path)


@pytest.mark.asyncio
async def test_create_project(svc):
    req = ProjectCreateRequest(name="Test Project")
    response, err = await svc.create_project(req)
    assert err is None
    assert response.name == "Test Project"
    assert response.revision == 1


@pytest.mark.asyncio
async def test_create_project_name_conflict(svc):
    req = ProjectCreateRequest(name="Duplicate")
    await svc.create_project(req)
    _, err = await svc.create_project(req)
    assert err == "project_name_conflict"


@pytest.mark.asyncio
async def test_list_projects(svc):
    await svc.create_project(ProjectCreateRequest(name="P1"))
    await svc.create_project(ProjectCreateRequest(name="P2"))
    result = await svc.list_projects()
    assert result.count == 2


@pytest.mark.asyncio
async def test_archive_and_restore(svc):
    resp, _ = await svc.create_project(ProjectCreateRequest(name="Archive Test"))
    arch, conflict = await svc.archive_project(resp.project_id, resp.revision)
    assert conflict is False
    assert arch.status == "archived"
    restored, conflict2 = await svc.restore_project(arch.project_id, arch.revision)
    assert conflict2 is False
    assert restored.status == "active"
