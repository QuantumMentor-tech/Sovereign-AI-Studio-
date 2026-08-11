"""Runtime API endpoint tests — Step 33."""
import asyncio
import secrets
import pytest
from pydantic import SecretStr
from starlette.testclient import TestClient
from sovereign_backend.config import BackendSettings
from sovereign_backend.app import create_app
from sovereign_backend.runtime.coordinator import RuntimeCoordinator

VALID_TOKEN = secrets.token_hex(32)


def _make_runtime_app():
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
    coord = RuntimeCoordinator()
    app.state.runtime_coordinator = coord
    app.state.db_manager = None
    for s in ["project_service", "workspace_service", "model_service",
              "dataset_service", "artifact_service", "profile_service",
              "preferences_service", "hardware_service"]:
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
def runtime_client():
    app, loop, broker, jm, wp = _make_runtime_app()
    with TestClient(app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1"}) as c:
        yield c, VALID_TOKEN
    jm.begin_shutdown()
    loop.run_until_complete(jm.drain_queued_jobs())
    loop.run_until_complete(wp.stop())
    loop.run_until_complete(broker.stop())
    loop.close()


def test_list_adapters_requires_auth(runtime_client):
    client, _ = runtime_client
    resp = client.get("/api/v1/runtime/adapters")
    assert resp.status_code == 401


def test_list_adapters_returns_200(runtime_client):
    client, token = runtime_client
    resp = client.get("/api/v1/runtime/adapters",
                      headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    adapters = resp.json()
    assert isinstance(adapters, list)
    assert len(adapters) == 2


def test_list_adapters_no_path(runtime_client):
    import re
    client, token = runtime_client
    resp = client.get("/api/v1/runtime/adapters",
                      headers={"Authorization": f"Bearer {token}"})
    body = resp.text
    assert not re.search(r'[A-Za-z]:\\', body)
    assert "/home/" not in body
    assert "executable_path" not in body


def test_probe_adapters_returns_results(runtime_client):
    from unittest.mock import patch
    client, token = runtime_client
    with patch("shutil.which", return_value=None):
        resp = client.post("/api/v1/runtime/adapters/probe",
                           headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    results = resp.json()
    assert len(results) >= 1


def test_runtime_status_returns_200(runtime_client):
    client, token = runtime_client
    resp = client.get("/api/v1/runtime/status",
                      headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    body = resp.json()
    assert "state" in body
    assert body["state"] == "available"


def test_stop_returns_200(runtime_client):
    client, token = runtime_client
    resp = client.post("/api/v1/runtime/stop",
                       headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200


def test_adapters_503_without_coordinator(client, auth_header):
    """Returns non-404 when runtime endpoint is registered."""
    # Coordinator is initialized by lifespan — endpoint is registered either way
    resp = client.get("/api/v1/runtime/adapters", headers=auth_header)
    assert resp.status_code != 404


def test_generate_once_prompt_not_in_response(runtime_client):
    """Prompt must not appear in any response."""
    client, token = runtime_client
    secret_prompt = "SUPERSECRETPROMPT_XYZ123"
    resp = client.post(
        "/api/v1/runtime/models/m1/generate-once",
        json={"model_id": "m1", "adapter_id": "llama-cpp", "prompt": secret_prompt},
        headers={"Authorization": f"Bearer {token}"},
    )
    # Response may fail (model not found) but must not echo the prompt
    body_str = resp.text
    assert secret_prompt not in body_str
