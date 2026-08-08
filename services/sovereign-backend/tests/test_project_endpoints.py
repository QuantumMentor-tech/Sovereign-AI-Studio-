"""Project API endpoint tests — Step 27."""
import pytest


def test_list_projects_requires_auth(client):
    assert client.get("/api/v1/projects").status_code == 401


def test_create_project_requires_auth(client):
    assert client.post("/api/v1/projects", json={"name": "Test"}).status_code == 401


def test_projects_endpoint_registered(client, auth_header):
    resp = client.get("/api/v1/projects", headers=auth_header)
    assert resp.status_code != 404  # 503 (no service) or 200


def test_get_project_requires_auth(client):
    assert client.get("/api/v1/projects/some-id").status_code == 401


def test_archive_endpoint_registered(client, auth_header):
    resp = client.post("/api/v1/projects/fake-id/archive",
                       json={"expected_revision": 1}, headers=auth_header)
    assert resp.status_code != 404


def test_no_delete_endpoint(client, auth_header):
    resp = client.delete("/api/v1/projects/fake-id", headers=auth_header)
    assert resp.status_code == 405  # Method Not Allowed


@pytest.fixture
def svc_client(tmp_path, valid_settings, valid_token):
    import asyncio
    from starlette.testclient import TestClient
    from sovereign_backend.app import create_app
    from sovereign_backend.events.broker import EventBroker
    from sovereign_backend.tasks.catalog import build_production_registry
    from sovereign_backend.jobs.manager import JobManager
    from sovereign_backend.jobs.worker_pool import WorkerPool
    from sovereign_backend.database.config import DatabaseConfig
    from sovereign_backend.database.manager import DatabaseManager
    from sovereign_backend.projects.service import ProjectService
    from sovereign_backend.workspaces.service import WorkspaceService

    app = create_app(valid_settings)
    app.state.service_state.mark_ready("127.0.0.1", 9999)
    loop = asyncio.new_event_loop()
    cfg = DatabaseConfig(data_dir=tmp_path)
    db_mgr = loop.run_until_complete(_init_db(cfg))
    app.state.db_manager = db_mgr
    app.state.profile_service = None
    app.state.preferences_service = None
    app.state.project_service = ProjectService(cfg.db_path)
    app.state.workspace_service = WorkspaceService(cfg.db_path)
    event_broker = EventBroker()
    app.state.event_broker = event_broker
    registry = build_production_registry()
    jm = JobManager(registry, broker=event_broker)
    wp = WorkerPool(jm)
    loop.run_until_complete(wp.start())
    app.state.job_manager = jm
    app.state.worker_pool = wp
    yield TestClient(app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1",
                                                                  "Authorization": f"Bearer {valid_token}"})
    jm.begin_shutdown()
    loop.run_until_complete(jm.drain_queued_jobs())
    loop.run_until_complete(wp.stop())
    loop.close()


async def _init_db(cfg):
    from sovereign_backend.database.manager import DatabaseManager
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


def test_create_and_list_projects(svc_client):
    resp = svc_client.post("/api/v1/projects", json={"name": "My Project"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "My Project"
    assert data["revision"] == 1

    resp2 = svc_client.get("/api/v1/projects")
    assert resp2.status_code == 200
    assert resp2.json()["count"] == 1


def test_create_duplicate_name_conflicts(svc_client):
    svc_client.post("/api/v1/projects", json={"name": "Unique"})
    resp = svc_client.post("/api/v1/projects", json={"name": "Unique"})
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "project_name_conflict"


def test_archive_project(svc_client):
    resp = svc_client.post("/api/v1/projects", json={"name": "Archive Me"})
    p_id = resp.json()["project_id"]
    arc = svc_client.post(f"/api/v1/projects/{p_id}/archive", json={"expected_revision": 1})
    assert arc.status_code == 200
    assert arc.json()["status"] == "archived"
