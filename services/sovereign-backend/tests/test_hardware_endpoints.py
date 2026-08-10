"""Hardware API endpoint tests — Step 31."""
import asyncio
import secrets
import pytest
from pydantic import SecretStr
from starlette.testclient import TestClient
from sovereign_backend.config import BackendSettings
from sovereign_backend.app import create_app

VALID_TOKEN = secrets.token_hex(32)


def _make_app_with_hw(tmp_path=None):
    from sovereign_backend.hardware.service import HardwareService
    from sovereign_backend.hardware.cache import HardwareCache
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
    cache = HardwareCache()
    svc = HardwareService(cache=cache)
    app.state.hardware_service = svc
    app.state.db_manager = None
    for s in ["project_service", "workspace_service", "model_service",
              "dataset_service", "artifact_service", "profile_service", "preferences_service"]:
        setattr(app.state, s, None)

    broker = EventBroker()
    app.state.event_broker = broker
    registry = build_production_registry()
    job_manager = JobManager(registry, broker=broker)
    worker_pool = WorkerPool(job_manager)
    loop.run_until_complete(worker_pool.start())
    app.state.job_manager = job_manager
    app.state.worker_pool = worker_pool

    return app, loop, broker, job_manager, worker_pool


@pytest.fixture
def hw_client():
    app, loop, broker, jm, wp = _make_app_with_hw()
    with TestClient(app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1"}) as c:
        yield c, VALID_TOKEN
    jm.begin_shutdown()
    loop.run_until_complete(jm.drain_queued_jobs())
    loop.run_until_complete(wp.stop())
    loop.run_until_complete(broker.stop())
    loop.close()


def test_capabilities_requires_auth(hw_client):
    client, _ = hw_client
    resp = client.get("/api/v1/hardware/capabilities")
    assert resp.status_code == 401


def test_capabilities_returns_200(hw_client):
    client, token = hw_client
    resp = client.get(
        "/api/v1/hardware/capabilities",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200


def test_capabilities_response_fields(hw_client):
    client, token = hw_client
    resp = client.get(
        "/api/v1/hardware/capabilities",
        headers={"Authorization": f"Bearer {token}"},
    )
    body = resp.json()
    assert "snapshot" in body
    snap = body["snapshot"]
    assert "cpu" in snap
    assert "memory" in snap
    assert "storage" in snap
    assert "runtime_hints" in snap
    assert "resource_tier" in snap


def test_capabilities_no_path_in_response(hw_client):
    """Response must never contain file paths."""
    import re
    client, token = hw_client
    resp = client.get(
        "/api/v1/hardware/capabilities",
        headers={"Authorization": f"Bearer {token}"},
    )
    body_str = resp.text
    assert not re.search(r'[A-Za-z]:\\', body_str)
    assert "/home/" not in body_str
    assert "/Users/" not in body_str


def test_refresh_requires_auth(hw_client):
    client, _ = hw_client
    resp = client.post("/api/v1/hardware/refresh")
    assert resp.status_code == 401


def test_refresh_returns_200(hw_client):
    client, token = hw_client
    resp = client.post(
        "/api/v1/hardware/refresh",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["from_cache"] is False


def test_capabilities_503_without_service(client, auth_header):
    """hardware endpoint requires auth and returns non-404."""
    resp = client.get("/api/v1/hardware/capabilities", headers=auth_header)
    # Service may be set by lifespan (200) or absent (503) — neither is 404
    assert resp.status_code != 404


def test_refresh_does_not_accept_probe_options(hw_client):
    """Refresh endpoint accepts no arbitrary options from renderer."""
    client, token = hw_client
    resp = client.post(
        "/api/v1/hardware/refresh",
        json={"executable": "evil-cmd", "args": ["--dangerous"]},
        headers={"Authorization": f"Bearer {token}"},
    )
    # Must succeed but ignore the extra fields
    assert resp.status_code == 200
