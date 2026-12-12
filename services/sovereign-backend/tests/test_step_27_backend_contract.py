"""Step 27 backend contract verification."""
import pytest
import pathlib


def test_projects_package_exists():
    pkg = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "projects"
    for f in ["__init__.py", "models.py", "repository.py", "service.py"]:
        assert (pkg / f).exists()


def test_workspaces_package_exists():
    pkg = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "workspaces"
    for f in ["__init__.py", "models.py", "repository.py", "service.py"]:
        assert (pkg / f).exists()


def test_migration_v3_exists():
    m = (pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "database" /
         "migration_definitions" / "v0003_projects_workspaces.py")
    assert m.exists()


def test_latest_schema_version_is_3():
    from sovereign_backend.database.migrations import LATEST_VERSION
    assert LATEST_VERSION == 25  # updated in Step 53


def test_no_hard_delete():
    import inspect
    from sovereign_backend.projects import repository as pr
    from sovereign_backend.workspaces import repository as wr
    for mod in (pr, wr):
        src = inspect.getsource(mod)
        assert "DELETE FROM sovereign_projects" not in src
        assert "DELETE FROM sovereign_workspaces" not in src


def test_no_filesystem_operations():
    import inspect
    from sovereign_backend.projects import service as ps
    from sovereign_backend.workspaces import service as ws
    for mod in (ps, ws):
        src = inspect.getsource(mod)
        assert "os.makedirs" not in src
        assert "subprocess" not in src
        assert "os.system" not in src


def test_project_endpoints_registered(client, auth_header):
    resp = client.get("/api/v1/projects", headers=auth_header)
    assert resp.status_code != 404


def test_workspace_endpoints_registered(client, auth_header):
    resp = client.get("/api/v1/workspaces/selection", headers=auth_header)
    assert resp.status_code != 404


def test_endpoint_count_27(client, auth_header):
    """New endpoints: list/create/get/update/archive/restore projects = 6,
    list/create/get/update/archive/restore workspaces = 6, get/set selection = 2 = 14 new."""
    protected_endpoints = [
        # Step 13-26 existing
        "/api/v1/health/ready",
        "/api/v1/meta/runtime",
        "/api/v1/tasks/catalog",
        "/api/v1/jobs",
        "/api/v1/jobs/events",
        "/api/v1/health/details",
        "/api/v1/profile",
        "/api/v1/preferences",
        # Step 27 new
        "/api/v1/projects",
        "/api/v1/workspaces/selection",
    ]
    for path in protected_endpoints:
        resp = client.get(path)
        assert resp.status_code == 401, f"{path} should require auth"


def test_no_external_network_in_projects_package():
    import re, pathlib
    for pkg_name in ("projects", "workspaces"):
        src_dir = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / pkg_name
        for f in src_dir.rglob("*.py"):
            src = f.read_text()
            assert not re.search(r"https?://(?!127\.0\.0\.1)", src)

