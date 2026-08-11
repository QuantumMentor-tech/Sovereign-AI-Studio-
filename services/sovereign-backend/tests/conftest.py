"""
Test fixtures for the Sovereign backend.
No real tokens. No persistent files. No external network. No global env leakage.
Uses Starlette TestClient (sync ASGI test client, included with FastAPI).
Step 23: Added event_broker to test_app fixture.
"""
from __future__ import annotations

import asyncio
import secrets
import pytest
from starlette.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.config import BackendSettings
from sovereign_backend.app import create_app
from sovereign_backend.tasks.registry import TaskRegistry
from sovereign_backend.jobs.manager import JobManager
from sovereign_backend.jobs.worker_pool import WorkerPool


VALID_TOKEN = secrets.token_hex(32)
WRONG_TOKEN = secrets.token_hex(32)


@pytest.fixture
def valid_token() -> str:
    return VALID_TOKEN


@pytest.fixture
def wrong_token() -> str:
    return WRONG_TOKEN


@pytest.fixture
def valid_settings() -> BackendSettings:
    return BackendSettings(
        host="127.0.0.1",
        port=0,
        auth_token=SecretStr(VALID_TOKEN),
        log_level="WARNING",
        enable_api_docs=False,
    )


@pytest.fixture
def test_app(valid_settings):
    """Create a test FastAPI app with injected settings, running job system, and event broker."""
    from sovereign_backend.tasks.catalog import build_production_registry
    from sovereign_backend.events.broker import EventBroker

    app = create_app(valid_settings)
    app.state.service_state.mark_ready("127.0.0.1", 9999)

    # Set up event broker
    event_broker = EventBroker()
    app.state.event_broker = event_broker

    # No database in unit tests — db_manager is None (database not configured)
    app.state.db_manager = None
    app.state.project_service = None
    app.state.workspace_service = None
    app.state.model_service = None
    app.state.dataset_service = None
    app.state.artifact_service = None
    app.state.profile_service = None
    app.state.preferences_service = None
    app.state.runtime_coordinator = None
    # hardware_service is initialized by lifespan — do not override here

    # Set up job system for tests (with broker)
    registry = build_production_registry()
    job_manager = JobManager(registry, broker=event_broker)

    # Start worker pool via event loop
    loop = asyncio.new_event_loop()
    worker_pool = WorkerPool(job_manager)
    loop.run_until_complete(worker_pool.start())

    app.state.job_manager = job_manager
    app.state.worker_pool = worker_pool

    yield app

    # Cleanup
    job_manager.begin_shutdown()
    loop.run_until_complete(job_manager.drain_queued_jobs())
    loop.run_until_complete(worker_pool.stop())
    loop.run_until_complete(event_broker.stop())
    loop.close()


@pytest.fixture
def client(test_app):
    """Starlette TestClient with Host header set to approved loopback."""
    with TestClient(test_app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1"}) as c:
        yield c


@pytest.fixture
def auth_header(valid_token) -> dict[str, str]:
    return {"Authorization": f"Bearer {valid_token}"}


@pytest.fixture
def request_id_header() -> dict[str, str]:
    return {"X-Request-ID": "test-request-1"}


@pytest.fixture
def job_manager(test_app) -> JobManager:
    return test_app.state.job_manager
