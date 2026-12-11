"""
Unified External LLM Provider Abstraction tests — Step 38.
"""
from __future__ import annotations
import sqlite3
import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.providers.base import BaseProviderAdapter
from sovereign_backend.providers.gateway import ProviderGatewayService
from sovereign_backend.providers.models import (
    NormalizedProviderModel,
    NormalizedUsage,
    ProviderCapabilities,
    ProviderError,
    ProviderGenerateRequest,
    ProviderGenerateResponse,
    ProviderMessage,
    ProviderProbeResult,
    ProviderStreamEvent,
)
from sovereign_backend.providers.network_policy import validate_provider_url
from sovereign_backend.providers.registry import ProviderRegistry


class _DummyProviderAdapter(BaseProviderAdapter):
    provider_id = "dummy-provider"
    display_name = "Dummy Provider"
    api_surface_version = "v1"
    capabilities = ProviderCapabilities()
    allowed_origins = ("https://api.example.com",)

    def __init__(self, *, fail_transient_once: bool = False):
        self.calls = 0
        self.fail_transient_once = fail_transient_once

    def probe(self, credential: str) -> ProviderProbeResult:
        if credential == "bad-key":
            return ProviderProbeResult(
                provider_id=self.provider_id,
                availability_state="unavailable",
                error_category="provider-authentication-failed",
                probed_at="2026-01-01T00:00:00Z",
            )
        return ProviderProbeResult(
            provider_id=self.provider_id,
            availability_state="available",
            api_surface_version=self.api_surface_version,
            probed_at="2026-01-01T00:00:00Z",
        )

    def list_models(self, credential: str, *, force_refresh: bool = False):
        return [
            NormalizedProviderModel(
                provider_id=self.provider_id,
                provider_model_id="dummy-1",
                display_name="Dummy 1",
            )
        ]

    def generate(self, request, credential, cancellation):
        self.calls += 1
        if self.fail_transient_once and self.calls == 1:
            raise ProviderError("provider-rate-limited", "Rate limited", retryable=True, retry_after_seconds=0.01)
        if cancellation.is_cancelled():
            raise ProviderError("provider-stream-interrupted", "Cancelled", retryable=False)
        return ProviderGenerateResponse(
            provider_id=self.provider_id,
            model_id=request.model_id,
            text="ok",
            finish_reason="stop",
            usage=NormalizedUsage(input_tokens=5, output_tokens=2, total_tokens=7, provider_reported=True),
        )

    def generate_stream(self, request, credential, cancellation, on_event):
        on_event(ProviderStreamEvent(event_type="started", sequence=1))
        on_event(ProviderStreamEvent(event_type="delta", sequence=2, text_delta="ok"))
        on_event(ProviderStreamEvent(event_type="completed", sequence=3, finish_reason="stop"))
        return self.generate(request, credential, cancellation)


def test_registry_rejects_duplicates_and_network_policy():
    reg = ProviderRegistry()
    adapter = _DummyProviderAdapter()
    reg.register(adapter)
    with pytest.raises(ValueError):
        reg.register(adapter)

    validate_provider_url("https://api.example.com/v1/models", allowed_origins=("https://api.example.com",))
    with pytest.raises(ProviderError):
        validate_provider_url("http://api.example.com/v1/models", allowed_origins=("http://api.example.com",))
    with pytest.raises(ProviderError):
        validate_provider_url("https://api.example.com/v1/models?api_key=secret", allowed_origins=("https://api.example.com",))
    with pytest.raises(ProviderError):
        validate_provider_url("https://127.0.0.1/v1/models", allowed_origins=("https://127.0.0.1",))


@pytest.mark.asyncio
async def test_gateway_explicit_confirmation_credentials_retry_and_privacy(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()

    conn = sqlite3.connect(str(mgr._config.db_path))
    ver = conn.execute("SELECT MAX(version) FROM sovereign_schema_migrations").fetchone()[0]
    conn.close()
    assert ver == 16  # updated in Step 44

    reg = ProviderRegistry()
    adapter = _DummyProviderAdapter(fail_transient_once=True)
    reg.register(adapter)

    gw = ProviderGatewayService(mgr._config.db_path, registry=reg)
    providers = gw.list_providers()
    assert len(providers) == 1
    assert providers[0].enabled is False
    assert providers[0].credential_configured is False

    # Set session credential -> never auto-enables
    rec = gw.set_credential("dummy-provider", "sk-secret-session-value")
    assert rec is not None
    assert rec.credential_configured is True
    assert rec.enabled is False

    # Probe succeeds but still disabled until explicit enable
    probe = gw.probe_provider("dummy-provider")
    assert probe.availability_state == "available"
    assert gw.get_provider("dummy-provider").enabled is False

    req_unconfirmed = ProviderGenerateRequest(
        provider_id="dummy-provider",
        model_id="dummy-1",
        messages=(ProviderMessage(role="user", content="secret prompt text"),),
        explicit_user_confirmed=False,
    )
    with pytest.raises(ProviderError):
        gw.generate(req_unconfirmed)

    # Enable explicitly, still rejects if unconfirmed or disabled
    gw.set_enabled("dummy-provider", True)
    req_ok = ProviderGenerateRequest(
        provider_id="dummy-provider",
        model_id="dummy-1",
        messages=(ProviderMessage(role="user", content="secret prompt text"),),
        explicit_user_confirmed=True,
    )
    resp = gw.generate(req_ok)
    assert resp.text == "ok"
    assert adapter.calls == 2  # Retried transient rate limit once

    # Verify credential, prompt, and output are NOT persisted in SQLite
    raw_db = mgr._config.db_path.read_bytes()
    assert b"sk-secret-session-value" not in raw_db
    assert b"secret prompt text" not in raw_db

    usage = gw.list_usage(provider_id="dummy-provider")
    assert len(usage) == 1
    assert usage[0].total_tokens == 7

    gw.shutdown()
    assert gw.credentials.has_credential("dummy-provider") is False


@pytest.mark.asyncio
async def test_provider_endpoints_require_auth(client, auth_header, tmp_path):
    assert client.get("/api/v1/providers").status_code == 401
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    client.app.state.db_manager = mgr
    res = client.get("/api/v1/providers", headers=auth_header)
    assert res.status_code == 200
    assert "providers" in res.json()
