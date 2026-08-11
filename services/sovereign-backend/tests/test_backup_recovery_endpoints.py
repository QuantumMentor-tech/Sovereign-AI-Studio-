"""Backup and recovery API endpoint tests — Step 30."""
import asyncio
import secrets
import pytest
from pathlib import Path
from pydantic import SecretStr
from starlette.testclient import TestClient
from sovereign_backend.config import BackendSettings
from sovereign_backend.app import create_app
from sovereign_backend.database.config import DatabaseConfig

VALID_TOKEN = secrets.token_hex(32)


async def _init_db(cfg):
    from sovereign_backend.database.manager import DatabaseManager
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.fixture
def app_with_db(tmp_path):
    from sovereign_backend.events.broker import EventBroker
    from sovereign_backend.tasks.catalog import build_production_registry
    from sovereign_backend.jobs.manager import JobManager
    from sovereign_backend.jobs.worker_pool import WorkerPool
    settings = BackendSettings(
        host="127.0.0.1", port=0,
        auth_token=SecretStr(VALID_TOKEN),
        log_level="WARNING", enable_api_docs=False,
    )
    app = create_app(settings)
    app.state.service_state.mark_ready("127.0.0.1", 9999)
    loop = asyncio.new_event_loop()
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = loop.run_until_complete(_init_db(cfg))
    app.state.db_manager = mgr
    for svc in ["project_service", "workspace_service", "model_service",
                "dataset_service", "artifact_service", "profile_service", "preferences_service"]:
        setattr(app.state, svc, None)
    broker = EventBroker()
    app.state.event_broker = broker
    registry = build_production_registry()
    job_manager = JobManager(registry, broker=broker)
    worker_pool = WorkerPool(job_manager)
    loop.run_until_complete(worker_pool.start())
    app.state.job_manager = job_manager
    app.state.worker_pool = worker_pool
    yield TestClient(app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1"}), tmp_path
    job_manager.begin_shutdown()
    loop.run_until_complete(job_manager.drain_queued_jobs())
    loop.run_until_complete(worker_pool.stop())
    loop.run_until_complete(broker.stop())
    loop.close()


def test_recovery_history_requires_auth(client):
    resp = client.get("/api/v1/recovery/history")
    assert resp.status_code == 401


def test_recovery_history_empty(app_with_db):
    client, _ = app_with_db
    resp = client.get(
        "/api/v1/recovery/history",
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    assert resp.status_code == 200
    assert resp.json() == []


def test_backup_create_endpoint(app_with_db):
    client, tmp_path = app_with_db
    out = str(tmp_path / "backup.sovbackup")
    resp = client.post(
        "/api/v1/backups/create",
        json={"output_path": out, "overwrite_confirmed": False},
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "backup_id" in body
    assert body["database_schema_version"] == 8  # updated in Step 33  # updated in Step 32


def test_backup_validate_endpoint(app_with_db):
    client, tmp_path = app_with_db
    out = str(tmp_path / "backup.sovbackup")
    # Create first
    client.post(
        "/api/v1/backups/create",
        json={"output_path": out, "overwrite_confirmed": False},
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    resp = client.post(
        "/api/v1/backups/validate",
        json={"source_path": out},
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    assert resp.status_code == 200
    assert resp.json()["valid"] is True


def test_export_create_endpoint(app_with_db):
    client, tmp_path = app_with_db
    out = str(tmp_path / "test.sovexport")
    resp = client.post(
        "/api/v1/exports/create",
        json={"output_path": out},
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "export_id" in body


def test_import_plan_endpoint(app_with_db):
    client, tmp_path = app_with_db
    # Create export first
    out = str(tmp_path / "test.sovexport")
    client.post(
        "/api/v1/exports/create",
        json={"output_path": out},
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    resp = client.post(
        "/api/v1/imports/plan",
        json={"source_path": out},
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "export_id" in body


def test_restore_validate_endpoint(app_with_db):
    client, tmp_path = app_with_db
    out = str(tmp_path / "backup.sovbackup")
    client.post(
        "/api/v1/backups/create",
        json={"output_path": out, "overwrite_confirmed": False},
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    resp = client.post(
        "/api/v1/recovery/restore/validate",
        json={"source_path": out},
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    assert resp.status_code == 200
    assert resp.json()["valid"] is True


def test_endpoints_503_without_db(client, auth_header):
    for path, body in [
        ("/api/v1/backups/create", {"output_path": "/tmp/x.sovbackup"}),
        ("/api/v1/exports/create", {"output_path": "/tmp/x.sovexport"}),
    ]:
        resp = client.post(path, json=body, headers=auth_header)
        assert resp.status_code == 503


def test_response_has_no_path(app_with_db):
    """API responses must never echo file system paths."""
    client, tmp_path = app_with_db
    out = str(tmp_path / "backup.sovbackup")
    resp = client.post(
        "/api/v1/backups/create",
        json={"output_path": out, "overwrite_confirmed": False},
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    import re
    body_str = resp.text
    assert not re.search(r'[A-Za-z]:\\', body_str), "Path found in response"
