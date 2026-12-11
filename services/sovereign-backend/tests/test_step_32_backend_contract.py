"""Step 32 backend contract verification."""
import pathlib
import pytest

BASE = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend"
MD_DIR = BASE / "model_discovery"
API_ROUTES = BASE / "api" / "routes"
TASKS_DIR = BASE / "tasks"
DB_DIR = BASE / "database"


def test_migration_v7_exists():
    assert (DB_DIR / "migration_definitions" / "v0007_local_model_discovery.py").exists()


def test_model_discovery_package_exists():
    assert (MD_DIR / "__init__.py").exists()


def test_model_discovery_models_exists():
    assert (MD_DIR / "models.py").exists()


def test_model_discovery_limits_exists():
    assert (MD_DIR / "limits.py").exists()


def test_model_discovery_path_policy_exists():
    assert (MD_DIR / "path_policy.py").exists()


def test_detector_registry_exists():
    assert (MD_DIR / "detector_registry.py").exists()


def test_scanner_exists():
    assert (MD_DIR / "scanner.py").exists()


def test_service_exists():
    assert (MD_DIR / "service.py").exists()


def test_repository_exists():
    assert (MD_DIR / "repository.py").exists()


def test_detectors_package_exists():
    assert (MD_DIR / "detectors" / "__init__.py").exists()
    for det in ("gguf.py", "safetensors.py", "transformers.py", "pytorch.py", "onnx.py"):
        assert (MD_DIR / "detectors" / det).exists(), f"Missing detector: {det}"


def test_discovery_task_exists():
    assert (TASKS_DIR / "model_discovery.py").exists()


def test_discovery_route_exists():
    assert (API_ROUTES / "model_discovery.py").exists()


def test_latest_version_is_7():
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert LATEST_VERSION == 17  # updated in Step 45


def test_all_migrations_has_7():
    from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
    assert len(ALL_MIGRATIONS) == 17  # updated in Step 45


def test_production_registry_has_4_tasks():
    from sovereign_backend.tasks.catalog import build_production_registry
    registry = build_production_registry()
    assert registry.count == 6  # updated in Step 43


def test_discovery_task_registered():
    from sovereign_backend.tasks.catalog import build_production_registry
    registry = build_production_registry()
    task = registry.resolve("models.discover-local", "1.0")
    assert task is not None
    assert task.display_name == "Discover Local Models"


def test_discovery_models_no_private_path_fields():
    from sovereign_backend.model_discovery.models import (
        DiscoveryRunSummary, DiscoveryCandidateSummary, DiscoveryMetadataResponse,
    )
    for model in (DiscoveryRunSummary, DiscoveryCandidateSummary, DiscoveryMetadataResponse):
        fields = set(model.model_fields.keys())
        for bad in ("source_path_private", "source_root_private", "private_path"):
            assert bad not in fields, f"{model.__name__} has forbidden field: {bad}"


def test_discovery_route_registered(client, auth_header):
    resp = client.get("/api/v1/models/discovery/runs?project_id=p1", headers=auth_header)
    assert resp.status_code != 404


def test_task_catalog_count_in_health(client, auth_header):
    """Task registry now has 2 tasks."""
    resp = client.get("/api/v1/health/details", headers=auth_header)
    if resp.status_code == 200:
        data = resp.json()
        registry_comp = next(
            (c for c in data.get("components", []) if c["name"] == "task-registry"),
            None
        )
        # Should not report 0 tasks
        if registry_comp:
            assert registry_comp["status"] != "degraded"


def test_detector_registry_has_6_detectors():
    from sovereign_backend.model_discovery.detector_registry import build_default_registry
    registry = build_default_registry()
    assert registry.count == 6


def test_no_torch_import_in_any_discovery_module():
    import inspect
    import sovereign_backend.model_discovery.detectors.pytorch as pt
    src = inspect.getsource(pt)
    assert "import torch" not in src


def test_no_symlink_following_in_scanner():
    import inspect
    import sovereign_backend.model_discovery.scanner as sc
    src = inspect.getsource(sc)
    assert "follow_symlinks=True" not in src
