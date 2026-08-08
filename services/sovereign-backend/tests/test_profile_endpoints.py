"""Profile API endpoint tests — Step 26."""
import pytest
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.profile.service import ProfileService


@pytest.fixture
def profile_client(test_app, auth_header):
    """TestClient with profile service initialized."""
    from starlette.testclient import TestClient
    return TestClient(test_app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1"})


def test_get_profile_requires_auth(client):
    resp = client.get("/api/v1/profile")
    assert resp.status_code == 401


def test_get_profile_when_service_unavailable(client, auth_header):
    """Without profile_service initialized, returns 503."""
    resp = client.get("/api/v1/profile", headers=auth_header)
    assert resp.status_code == 503


def test_profile_endpoint_registered(client, auth_header):
    resp = client.get("/api/v1/profile", headers=auth_header)
    # 503 (service not initialized in unit tests) — not 404
    assert resp.status_code != 404


def test_put_profile_requires_auth(client):
    resp = client.put("/api/v1/profile", json={"locale": "en", "time_zone": "UTC", "expected_revision": 1})
    assert resp.status_code == 401


@pytest.fixture
def app_with_profile(tmp_path, valid_settings):
    """App with profile service initialized."""
    from starlette.testclient import TestClient
    from sovereign_backend.app import create_app
    from sovereign_backend.events.broker import EventBroker
    from sovereign_backend.tasks.catalog import build_production_registry
    from sovereign_backend.jobs.manager import JobManager
    from sovereign_backend.jobs.worker_pool import WorkerPool
    import asyncio

    app = create_app(valid_settings)
    app.state.service_state.mark_ready("127.0.0.1", 9999)

    loop = asyncio.new_event_loop()
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr_db = loop.run_until_complete(_async_init_db(cfg))
    app.state.db_manager = mgr_db

    profile_svc = ProfileService(cfg.db_path)
    app.state.profile_service = profile_svc

    from sovereign_backend.preferences.service import PreferencesService
    prefs_svc = PreferencesService(cfg.db_path)
    app.state.preferences_service = prefs_svc

    event_broker = EventBroker()
    app.state.event_broker = event_broker
    registry = build_production_registry()
    job_manager = JobManager(registry, broker=event_broker)
    worker_pool = WorkerPool(job_manager)
    loop.run_until_complete(worker_pool.start())
    app.state.job_manager = job_manager
    app.state.worker_pool = worker_pool

    yield TestClient(app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1"})

    job_manager.begin_shutdown()
    loop.run_until_complete(job_manager.drain_queued_jobs())
    loop.run_until_complete(worker_pool.stop())
    loop.close()


async def _async_init_db(cfg):
    from sovereign_backend.database.manager import DatabaseManager
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


def test_get_profile_returns_defaults(app_with_profile, valid_token):
    resp = app_with_profile.get("/api/v1/profile", headers={"Authorization": f"Bearer {valid_token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["locale"] == "en"
    assert data["time_zone"] == "UTC"
    assert data["revision"] == 1


def test_put_profile_updates(app_with_profile, valid_token):
    resp = app_with_profile.put(
        "/api/v1/profile",
        json={"display_name": "Alice", "locale": "en-US", "time_zone": "Asia/Karachi", "expected_revision": 1},
        headers={"Authorization": f"Bearer {valid_token}"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["display_name"] == "Alice"
    assert data["revision"] == 2


def test_put_profile_conflict(app_with_profile, valid_token):
    resp = app_with_profile.put(
        "/api/v1/profile",
        json={"locale": "en", "time_zone": "UTC", "expected_revision": 999},
        headers={"Authorization": f"Bearer {valid_token}"},
    )
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "profile_revision_conflict"
