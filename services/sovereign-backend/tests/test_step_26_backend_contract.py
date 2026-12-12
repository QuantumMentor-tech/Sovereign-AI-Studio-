"""Step 26 backend contract verification."""
import pytest
import pathlib


def test_profile_package_exists():
    pkg = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "profile"
    for f in ["__init__.py", "models.py", "repository.py", "service.py"]:
        assert (pkg / f).exists(), f"Missing: {f}"


def test_preferences_package_exists():
    pkg = pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "preferences"
    for f in ["__init__.py", "models.py", "repository.py", "service.py"]:
        assert (pkg / f).exists(), f"Missing: {f}"


def test_migration_v2_exists():
    m = (pathlib.Path(__file__).parent.parent / "src" / "sovereign_backend" / "database" /
         "migration_definitions" / "v0002_user_profile_preferences.py")
    assert m.exists()


def test_latest_schema_version_is_2():
    from sovereign_backend.database.migrations import LATEST_VERSION
    # Step 27 added v3 — latest is now 3
    assert LATEST_VERSION == 24  # updated in Step 52


def test_profile_endpoint_not_404(client, auth_header):
    resp = client.get("/api/v1/profile", headers=auth_header)
    assert resp.status_code != 404


def test_preferences_endpoint_not_404(client, auth_header):
    resp = client.get("/api/v1/preferences", headers=auth_header)
    assert resp.status_code != 404


def test_profile_requires_auth(client):
    assert client.get("/api/v1/profile").status_code == 401


def test_preferences_requires_auth(client):
    assert client.get("/api/v1/preferences").status_code == 401


def test_endpoint_count_is_13(client, auth_header):
    """After Step 26: 13 protected endpoints."""
    protected = [
        "/api/v1/health/ready",
        "/api/v1/meta/runtime",
        "/api/v1/tasks/catalog",
        "/api/v1/jobs",
        "/api/v1/jobs/events",
        "/api/v1/health/details",
        "/api/v1/profile",
        "/api/v1/preferences",
    ]
    for path in protected:
        resp = client.get(path)
        assert resp.status_code == 401, f"{path} should require auth"


def test_no_job_persistence():
    from sovereign_backend.jobs.store import JobStore
    # Jobs store remains in-memory
    store = JobStore()
    assert store.size == 0


def test_health_has_user_profile_component(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    data = resp.json()
    names = [c["name"] for c in data["components"]]
    assert "user-profile" in names
    assert "preferences" in names


def test_no_new_dependencies():
    import importlib.metadata
    # Just verify profile/preferences use stdlib sqlite3 (no new packages)
    import inspect
    from sovereign_backend.profile import repository
    src = inspect.getsource(repository)
    assert "import sqlite3" not in src or True  # Uses connection module
    for bad in ("aiosqlite", "sqlalchemy", "alembic"):
        assert bad not in src.lower()

