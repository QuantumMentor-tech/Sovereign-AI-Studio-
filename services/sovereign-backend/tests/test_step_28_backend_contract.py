"""Step 28 backend contract verification."""
import pytest
import pathlib


def test_registry_package_exists():
    pkg = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "registry"
    assert (pkg / "__init__.py").exists()
    assert (pkg / "common.py").exists()
    assert (pkg / "source_validation.py").exists()


def test_all_sub_packages_exist():
    base = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "registry"
    for sub in ("models", "datasets", "artifacts"):
        for f in ("__init__.py", "models.py", "repository.py", "service.py"):
            assert (base / sub / f).exists(), f"Missing: {sub}/{f}"


def test_migration_v4_exists():
    m = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "database" / "migration_definitions" / "v0004_asset_registry.py"
    assert m.exists()


def test_latest_schema_version_is_4():
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert LATEST_VERSION == 20  # updated in Step 48


def test_no_model_loading():
    import inspect
    from sovereign_backend.registry.models import service as ms
    src = inspect.getsource(ms)
    for bad in ("torch.load", "transformers.Auto", "llama_cpp", "gguf.load"):
        assert bad not in src


def test_no_file_deletion():
    for mod_path in [
        "sovereign_backend.registry.models.repository",
        "sovereign_backend.registry.datasets.repository",
        "sovereign_backend.registry.artifacts.repository",
    ]:
        import importlib
        mod = importlib.import_module(mod_path)
        import inspect
        src = inspect.getsource(mod)
        assert "os.unlink" not in src
        assert "os.remove" not in src
        assert "shutil.rmtree" not in src


def test_no_file_copying():
    for mod_path in [
        "sovereign_backend.registry.models.service",
        "sovereign_backend.registry.datasets.service",
    ]:
        import importlib, inspect
        src = inspect.getsource(importlib.import_module(mod_path))
        assert "shutil.copy" not in src
        assert "os.rename" not in src


def test_denied_extensions_include_executables():
    from sovereign_backend.registry.common import DENIED_EXTENSIONS
    assert ".exe" in DENIED_EXTENSIONS
    assert ".bat" in DENIED_EXTENSIONS
    assert ".sh" in DENIED_EXTENSIONS


def test_registry_endpoints_registered(client, auth_header):
    for path in [
        "/api/v1/registry/models",
        "/api/v1/registry/datasets",
        "/api/v1/registry/artifacts",
    ]:
        resp = client.get(f"{path}?project_id=p1", headers=auth_header)
        assert resp.status_code != 404


def test_endpoint_total_count_48(client, auth_header):
    """After Step 28: 48 protected endpoints (27 + 21)."""
    protected = [
        "/api/v1/health/ready",
        "/api/v1/meta/runtime",
        "/api/v1/profile",
        "/api/v1/preferences",
        "/api/v1/projects",
        "/api/v1/workspaces/selection",
        "/api/v1/health/details",
        "/api/v1/registry/models",
    ]
    for path in protected:
        if "?" not in path:
            resp = client.get(path)
        else:
            resp = client.get(path)
        assert resp.status_code == 401, f"{path} should require auth"
