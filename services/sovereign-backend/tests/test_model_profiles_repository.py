"""Model profile repository tests — Step 34."""
import asyncio
import json

import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.model_profiles.repository import ModelProfileRepository
from sovereign_backend.model_profiles.service import ModelProfileService


@pytest.fixture
def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    return mgr


def _make_repo(db) -> ModelProfileRepository:
    return ModelProfileRepository(db._config.db_path, db._config.busy_timeout_ms)


@pytest.mark.asyncio
async def test_create_and_get_family(ready_db):
    repo = _make_repo(ready_db)
    fid = repo.create_family("proj-1", "Llama Family", description="Test family")
    family = repo.get_family(fid)
    assert family is not None
    assert family["name"] == "Llama Family"
    assert family["project_id"] == "proj-1"


@pytest.mark.asyncio
async def test_list_families(ready_db):
    repo = _make_repo(ready_db)
    repo.create_family("proj-1", "Family A")
    repo.create_family("proj-1", "Family B")
    families = repo.list_families("proj-1")
    assert len(families) == 2


@pytest.mark.asyncio
async def test_create_variant(ready_db):
    repo = _make_repo(ready_db)
    vid = repo.upsert_variant("model-001", "Q4_K_M", "verified", "Q4_K_M")
    variant = repo.get_variant("model-001")
    assert variant is not None
    assert variant["quantization"] == "Q4_K_M"
    assert variant["quantization_confidence"] == "verified"


@pytest.mark.asyncio
async def test_upsert_variant_updates_existing(ready_db):
    repo = _make_repo(ready_db)
    repo.upsert_variant("model-001", "unknown", "unknown")
    repo.upsert_variant("model-001", "Q8_0", "verified")
    v = repo.get_variant("model-001")
    assert v["quantization"] == "Q8_0"
    assert v["quantization_confidence"] == "verified"


@pytest.mark.asyncio
async def test_variant_update_preserves_runtime_compatibility(ready_db):
    repo = _make_repo(ready_db)
    repo.upsert_variant(
        "model-001", "Q4_K_M", "verified",
        runtime_compatibility=["llama-cpp"],
    )
    service = ModelProfileService(ready_db._config.db_path)
    service.update_variant("model-001", quantization="Q8_0")
    variant = repo.get_variant("model-001")
    assert json.loads(variant["runtime_compatibility_json"]) == ["llama-cpp"]


@pytest.mark.asyncio
async def test_variant_update_records_user_reported_label(ready_db):
    repo = _make_repo(ready_db)
    repo.upsert_variant("model-001", "Q4_K_M", "verified", "metadata:Q4_K_M")
    service = ModelProfileService(ready_db._config.db_path)
    service.update_variant("model-001", quantization="q8-0")
    variant = repo.get_variant("model-001")
    assert variant["quantization"] == "Q8_0"
    assert variant["quantization_confidence"] == "reported"
    assert variant["quantization_original_label"] == "q8-0"


@pytest.mark.asyncio
async def test_variant_update_rejects_unknown_quantization(ready_db):
    repo = _make_repo(ready_db)
    repo.upsert_variant("model-001", "Q4_K_M", "verified")
    service = ModelProfileService(ready_db._config.db_path)
    with pytest.raises(ValueError, match="unsupported_quantization"):
        service.update_variant("model-001", quantization="invented-format")


@pytest.mark.asyncio
async def test_assign_missing_variant_rejected(ready_db):
    repo = _make_repo(ready_db)
    with pytest.raises(ValueError, match="variant_not_found"):
        repo.assign_to_family("missing", "family-1")


@pytest.mark.asyncio
async def test_create_profile(ready_db):
    repo = _make_repo(ready_db)
    pid = repo.create_profile(
        model_id="m1", name="Default CPU", runtime_adapter_id="llama-cpp",
        compute_mode="cpu", context_size=2048, cpu_threads=4, batch_size=512,
        gpu_offload_layers=0, memory_map_enabled=True, memory_lock_enabled=False,
        execution_timeout_seconds=120,
    )
    profile = repo.get_profile(pid)
    assert profile is not None
    assert profile["name"] == "Default CPU"
    assert profile["is_default"] == 1  # First profile is default


@pytest.mark.asyncio
async def test_one_default_profile_per_model(ready_db):
    repo = _make_repo(ready_db)
    p1 = repo.create_profile("m1", "Profile 1", "llama-cpp", "cpu", 2048, 4, 512, 0, True, False, 120)
    p2 = repo.create_profile("m1", "Profile 2", "llama-cpp", "cpu", 1024, 4, 512, 0, True, False, 120)
    # Second profile should not be default
    prof1 = repo.get_profile(p1)
    prof2 = repo.get_profile(p2)
    assert prof1["is_default"] == 1
    assert prof2["is_default"] == 0


@pytest.mark.asyncio
async def test_set_default_clears_previous(ready_db):
    repo = _make_repo(ready_db)
    p1 = repo.create_profile("m1", "P1", "llama-cpp", "cpu", 2048, 4, 512, 0, True, False, 120)
    p2 = repo.create_profile("m1", "P2", "llama-cpp", "cpu", 1024, 4, 512, 0, True, False, 120)
    repo.set_default(p2, expected_revision=1)
    assert not repo.get_profile(p1)["is_default"]
    assert repo.get_profile(p2)["is_default"]


@pytest.mark.asyncio
async def test_revision_conflict(ready_db):
    repo = _make_repo(ready_db)
    pid = repo.create_profile("m1", "P", "llama-cpp", "cpu", 2048, 4, 512, 0, True, False, 120)
    with pytest.raises(ValueError, match="revision_conflict"):
        repo.update_profile(pid, expected_revision=99, name="Updated")


@pytest.mark.asyncio
async def test_archive_and_restore(ready_db):
    repo = _make_repo(ready_db)
    p1 = repo.create_profile("m1", "P1", "llama-cpp", "cpu", 2048, 4, 512, 0, True, False, 120)
    p2 = repo.create_profile("m1", "P2", "llama-cpp", "cpu", 1024, 4, 512, 0, True, False, 120)
    # Set p2 as default so we can archive p1
    # p1 is default — cannot archive
    with pytest.raises(ValueError, match="cannot_archive_default"):
        repo.archive_profile(p1)
    # Change default to p2, then archive p1
    repo.set_default(p2, expected_revision=1)
    repo.archive_profile(p1)
    assert repo.get_profile(p1)["status"] == "archived"
    # Restore
    repo.restore_profile(p1)
    assert repo.get_profile(p1)["status"] == "active"


@pytest.mark.asyncio
async def test_missing_profile_archive_and_restore_rejected(ready_db):
    repo = _make_repo(ready_db)
    with pytest.raises(ValueError, match="profile_not_found"):
        repo.archive_profile("missing")
    with pytest.raises(ValueError, match="profile_not_found"):
        repo.restore_profile("missing")


@pytest.mark.asyncio
async def test_duplicate_profile_name_is_validated(ready_db):
    repo = _make_repo(ready_db)
    profile_id = repo.create_profile(
        "m1", "P", "llama-cpp", "cpu", 2048, 4, 512, 0,
        True, False, 120,
    )
    service = ModelProfileService(ready_db._config.db_path)
    with pytest.raises(ValueError, match="1–100"):
        service.duplicate_profile(profile_id, " ")
    with pytest.raises(ValueError, match="1–100"):
        service.duplicate_profile(profile_id, "x" * 101)


@pytest.mark.asyncio
async def test_no_hard_deletion(ready_db):
    """Profiles must not be hard-deleted — only archived."""
    repo = _make_repo(ready_db)
    pid = repo.create_profile("m1", "P", "llama-cpp", "cpu", 2048, 4, 512, 0, True, False, 120)
    assert repo.get_profile(pid) is not None
    # No delete method exists
    assert not hasattr(repo, "delete_profile")


@pytest.mark.asyncio
async def test_recommendation_saved(ready_db):
    repo = _make_repo(ready_db)
    rid = repo.save_recommendation(
        model_id="m1",
        recommendation_json={"suggested_context_size": 2048},
        resource_tier="standard",
        expires_at="2099-01-01T00:00:00+00:00",
    )
    recs = repo.get_recommendations("m1")
    assert len(recs) == 1
    assert recs[0]["recommendation_id"] == rid
    assert recs[0]["recommendation"] == {"suggested_context_size": 2048}
    assert "recommendation_json" not in recs[0]


@pytest.mark.asyncio
async def test_recommendation_keeps_caller_identity(ready_db):
    repo = _make_repo(ready_db)
    rid = repo.save_recommendation(
        model_id="m1",
        recommendation_json={"recommendation_id": "rec-1"},
        resource_tier="standard",
        expires_at="2099-01-01T00:00:00+00:00",
        recommendation_id="rec-1",
    )
    assert rid == "rec-1"
    assert repo.get_recommendations("m1")[0]["recommendation_id"] == "rec-1"


@pytest.mark.asyncio
async def test_recommendations_limited_to_5(ready_db):
    repo = _make_repo(ready_db)
    for i in range(7):
        repo.save_recommendation(
            f"m1", {"n": i}, "standard", "2099-01-01T00:00:00+00:00"
        )
    recs = repo.get_recommendations("m1")
    assert len(recs) <= 5
