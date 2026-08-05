"""
Test fixtures for the Sovereign backend.
No real tokens. No persistent files. No external network. No global env leakage.
Uses Starlette TestClient (sync ASGI test client, included with FastAPI).
"""
from __future__ import annotations

import secrets
import pytest
from starlette.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.config import BackendSettings
from sovereign_backend.app import create_app


VALID_TOKEN = secrets.token_hex(32)   # 64 hex chars — always >= 32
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
    """Create a test FastAPI app with injected settings and state pre-marked ready."""
    app = create_app(valid_settings)
    app.state.service_state.mark_ready("127.0.0.1", 9999)
    return app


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
