"""Model service tests — Step 28."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.projects.repository import ProjectRepository
from sovereign_backend.registry.models.service import ModelService
from sovereign_backend.registry.models.models import ModelCreateRequest


@pytest.fixture
async def setup(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    pr = ProjectRepository(cfg.db_path)
    p = pr.create("Project", None)
    return ModelService(cfg.db_path), p


@pytest.mark.asyncio
async def test_create_metadata_only(setup):
    svc, p = setup
    req = ModelCreateRequest(project_id=p.project_id, name="GPT-2", model_format="safetensors", source_mode="metadata-only")
    response, err = await svc.create_model(req)
    assert err is None
    assert response.availability_state == "unknown"
    assert response.source_name is None


@pytest.mark.asyncio
async def test_list_models(setup):
    svc, p = setup
    await svc.create_model(ModelCreateRequest(project_id=p.project_id, name="M1", model_format="gguf"))
    await svc.create_model(ModelCreateRequest(project_id=p.project_id, name="M2", model_format="gguf"))
    result = await svc.list_models(p.project_id)
    assert result.count == 2


@pytest.mark.asyncio
async def test_response_has_no_source_path(setup):
    svc, p = setup
    req = ModelCreateRequest(project_id=p.project_id, name="M", model_format="gguf", source_mode="metadata-only")
    response, _ = await svc.create_model(req)
    # Response model must not have source_path field
    assert not hasattr(response, "source_path")


@pytest.mark.asyncio
async def test_revision_conflict(setup):
    svc, p = setup
    from sovereign_backend.registry.models.models import ModelUpdateRequest
    req = ModelCreateRequest(project_id=p.project_id, name="M", model_format="gguf")
    response, _ = await svc.create_model(req)
    upd_req = ModelUpdateRequest(name="Updated", expected_revision=99)
    result, conflict = await svc.update_model(response.model_id, upd_req)
    assert conflict is True
