"""Discovery repository tests — Step 32."""
import pytest
from pathlib import Path
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.model_discovery.repository import DiscoveryRepository


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.mark.asyncio
async def test_create_and_get_run(ready_db):
    repo = DiscoveryRepository(ready_db._config.db_path)
    run_id = repo.create_run("proj-1", None, "directory", "/private/path/models")
    run = repo.get_run(run_id)
    assert run is not None
    assert run["discovery_run_id"] == run_id
    assert "source_root_private" not in run  # Must not expose private path


@pytest.mark.asyncio
async def test_run_status_update(ready_db):
    repo = DiscoveryRepository(ready_db._config.db_path)
    run_id = repo.create_run("proj-1", None, "directory", "/private/models")
    repo.update_run_status(run_id, "succeeded", visited=100, candidate_count=5)
    run = repo.get_run(run_id)
    assert run["status"] == "succeeded"
    assert run["visited_entry_count"] == 100
    assert run["candidate_count"] == 5


@pytest.mark.asyncio
async def test_save_and_list_candidates(ready_db):
    repo = DiscoveryRepository(ready_db._config.db_path)
    run_id = repo.create_run("proj-1", None, "directory", "/private/models")
    candidates = [
        {
            "package_kind": "gguf",
            "source_kind": "single-file",
            "source_path_private": "/private/models/model.gguf",
            "safe_name": "model.gguf",
            "architecture_hint": "llama",
            "metadata_confidence": "verified",
        }
    ]
    ids = repo.save_candidates(run_id, candidates)
    assert len(ids) == 1
    listed = repo.list_candidates(run_id)
    assert len(listed) == 1
    # Private path must not be returned
    assert "source_path_private" not in listed[0]


@pytest.mark.asyncio
async def test_candidate_state_update(ready_db):
    repo = DiscoveryRepository(ready_db._config.db_path)
    run_id = repo.create_run("proj-1", None, "single-file", "/private/m.gguf")
    ids = repo.save_candidates(run_id, [{
        "package_kind": "gguf",
        "source_kind": "single-file",
        "source_path_private": "/private/m.gguf",
        "safe_name": "m.gguf",
        "metadata_confidence": "verified",
    }])
    cid = ids[0]
    repo.update_candidate_state(cid, "registered", "model-001")
    c = repo.get_candidate(cid)
    assert c["candidate_state"] == "registered"
    assert c["registered_model_id"] == "model-001"
    assert "source_path_private" not in c


@pytest.mark.asyncio
async def test_duplicate_source_detection(ready_db):
    repo = DiscoveryRepository(ready_db._config.db_path)
    # Create a source
    repo.create_source(
        model_id="model-001",
        source_kind="single-file",
        source_path_private="/private/model.gguf",
        safe_name="model.gguf",
        package_kind="gguf",
    )
    # Try to find it by private path
    existing = repo.find_source_by_private_path("/private/model.gguf")
    assert existing is not None
    assert existing["model_id"] == "model-001"
    assert "source_path_private" not in existing


@pytest.mark.asyncio
async def test_upsert_metadata(ready_db):
    repo = DiscoveryRepository(ready_db._config.db_path)
    repo.upsert_metadata(
        model_id="model-001",
        architecture_hint="llama",
        context_length=4096,
        metadata_confidence="verified",
        runtime_compatibility=["llama-cpp"],
    )
    meta = repo.get_metadata("model-001")
    assert meta is not None
    assert meta["architecture_hint"] == "llama"
    assert meta["context_length"] == 4096


@pytest.mark.asyncio
async def test_source_refresh_missing(ready_db):
    repo = DiscoveryRepository(ready_db._config.db_path)
    repo.create_source(
        model_id="model-002",
        source_kind="single-file",
        source_path_private="/nonexistent/path/model.gguf",
        safe_name="model.gguf",
        package_kind="gguf",
    )
    state = repo.refresh_source_availability("model-002")
    assert state == "missing"
