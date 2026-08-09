"""
Database schema API endpoint tests — Step 29.
Tests GET /api/v1/database/schema and GET /api/v1/database/migrations/plan.
"""
from __future__ import annotations
import asyncio
import secrets
import pytest
from pydantic import SecretStr
from starlette.testclient import TestClient
from sovereign_backend.config import BackendSettings
from sovereign_backend.app import create_app
from sovereign_backend.database.config import DatabaseConfig


VALID_TOKEN = secrets.token_hex(32)


async def _async_init_db(cfg: DatabaseConfig):
    from sovereign_backend.database.manager import DatabaseManager
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


@pytest.fixture
def app_with_db(tmp_path):
    """App fixture with real database manager."""
    from sovereign_backend.events.broker import EventBroker
    from sovereign_backend.tasks.catalog import build_production_registry
    from sovereign_backend.jobs.manager import JobManager
    from sovereign_backend.jobs.worker_pool import WorkerPool

    settings = BackendSettings(
        host="127.0.0.1",
        port=0,
        auth_token=SecretStr(VALID_TOKEN),
        log_level="WARNING",
        enable_api_docs=False,
    )
    app = create_app(settings)
    app.state.service_state.mark_ready("127.0.0.1", 9999)

    loop = asyncio.new_event_loop()
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = loop.run_until_complete(_async_init_db(cfg))
    app.state.db_manager = mgr

    # Set remaining services to None
    app.state.project_service = None
    app.state.workspace_service = None
    app.state.model_service = None
    app.state.dataset_service = None
    app.state.artifact_service = None
    app.state.profile_service = None
    app.state.preferences_service = None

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
    loop.run_until_complete(event_broker.stop())
    loop.close()


def test_schema_endpoint_requires_auth(app_with_db):
    resp = app_with_db.get("/api/v1/database/schema")
    assert resp.status_code == 401


def test_schema_endpoint_returns_200(app_with_db):
    resp = app_with_db.get(
        "/api/v1/database/schema",
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    assert resp.status_code == 200


def test_schema_endpoint_response_fields(app_with_db):
    resp = app_with_db.get(
        "/api/v1/database/schema",
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    body = resp.json()
    assert "current_schema_version" in body
    assert "latest_supported_schema_version" in body
    assert "minimum_supported_schema_version" in body
    assert "migration_status" in body
    assert "pending_migration_count" in body
    assert "backup_required" in body
    assert "schema_compatible" in body
    assert "schema_fingerprint_short" in body
    assert "plan_state" in body


def test_schema_endpoint_no_path_in_response(app_with_db):
    """Schema endpoint must never expose a file system path."""
    resp = app_with_db.get(
        "/api/v1/database/schema",
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    body_str = resp.text
    # No Windows absolute path (e.g., C:\...)
    import re
    assert not re.search(r'[A-Za-z]:\\', body_str)


def test_migration_plan_endpoint_requires_auth(app_with_db):
    resp = app_with_db.get("/api/v1/database/migrations/plan")
    assert resp.status_code == 401


def test_migration_plan_endpoint_returns_200(app_with_db):
    resp = app_with_db.get(
        "/api/v1/database/migrations/plan",
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    assert resp.status_code == 200


def test_migration_plan_response_fields(app_with_db):
    resp = app_with_db.get(
        "/api/v1/database/migrations/plan",
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    body = resp.json()
    assert "plan_state" in body
    assert "current_schema_version" in body
    assert "target_schema_version" in body
    assert "pending_migrations" in body
    assert "backup_required" in body
    assert "auto_apply_allowed" in body
    assert "blocking_reasons" in body


def test_migration_plan_current_for_fresh_db(app_with_db):
    resp = app_with_db.get(
        "/api/v1/database/migrations/plan",
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    body = resp.json()
    assert body["plan_state"] == "current"
    assert body["pending_migrations"] == []


def test_schema_endpoint_503_when_db_unavailable(client, auth_header):
    """Returns 503 when db_manager is None (unit test fixture)."""
    resp = client.get("/api/v1/database/schema", headers=auth_header)
    assert resp.status_code == 503


def test_schema_endpoint_schema_compatible_true(app_with_db):
    """schema_compatible is True for a fresh bootstrapped DB."""
    resp = app_with_db.get(
        "/api/v1/database/schema",
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    body = resp.json()
    assert body["schema_compatible"] is True


def test_schema_endpoint_migration_status_current(app_with_db):
    """migration_status is 'current' for a fresh bootstrapped DB."""
    resp = app_with_db.get(
        "/api/v1/database/schema",
        headers={"Authorization": f"Bearer {VALID_TOKEN}"},
    )
    body = resp.json()
    assert body["migration_status"] == "current"
    assert body["pending_migration_count"] == 0
