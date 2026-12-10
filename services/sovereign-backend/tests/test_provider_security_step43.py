"""
Comprehensive tests for Phase 7 Step 43:
API-Key Security, Privacy, Cost, and Usage Controls.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient
from pydantic import SecretStr

import pytest
from sovereign_backend.app import create_app
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.provider_security import ProviderSecurityService


async def _setup_db(tmp_path: Path) -> Path:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return cfg.db_path


@pytest.mark.asyncio
async def test_credential_broker_never_persists_secret_in_sqlite(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    svc = ProviderSecurityService(db_path)
    secret = "sk-test-super-secret-value-1234567890"

    meta, lease = svc.broker.activate_credential(
        provider_id="openai",
        secret_value=secret,
        display_label="My OpenAI Key",
        storage_mode="os-encrypted",
    )
    assert meta.provider_id == "openai"
    assert meta.credential_state == "configured-persistent"
    assert lease.provider_id == "openai"
    assert svc.broker.get_secret("openai") == secret

    # Verify SQLite does not contain the secret anywhere
    with sqlite3.connect(str(db_path)) as conn:
        rows = conn.execute(
            "SELECT * FROM sovereign_provider_credential_metadata"
        ).fetchall()
        assert len(rows) == 1
        assert secret not in str(rows[0])

    # Shutdown clears in-memory secrets
    svc.shutdown()
    assert svc.broker.get_secret("openai") is None


@pytest.mark.asyncio
async def test_outbound_preview_detects_secrets_and_local_paths(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    svc = ProviderSecurityService(db_path)
    svc.state_controller.update_state(external_providers_enabled=True)
    svc.broker.activate_credential(
        provider_id="openai",
        secret_value="sk-vault-secret-abcdef123456",
        display_label="Key",
    )
    svc.privacy_policy.grant_consent(provider_id="openai", scope="this-provider")

    preview = svc.privacy_policy.evaluate_outbound_request(
        provider_id="openai",
        provider_model_id="gpt-4o-mini",
        system_instruction="You are helpful.",
        messages=[
            {
                "role": "user",
                "content": r"Read C:\Users\alice\secrets.txt and use sk-proj-abcdefghijklmnop123456",
            }
        ],
        max_output_tokens=512,
    )
    assert len(preview.secret_findings) >= 1
    assert len(preview.path_findings) >= 1
    assert any("secret" in r.lower() for r in preview.blocked_reasons)


@pytest.mark.asyncio
async def test_pricing_budgets_and_unknown_cost_policy(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    svc = ProviderSecurityService(db_path)

    # Unknown cost policy defaults to 'confirm'
    svc.budgets.upsert_policy(
        scope="daily",
        currency="USD",
        soft_limit_minor_units=800,
        hard_limit_minor_units=1000,
        unknown_cost_policy="confirm",
    )
    res_unknown = svc.budgets.evaluate_request(
        provider_id="openai",
        provider_model_id="unknown-model",
        estimated_cost_minor_units=None,
        cost_confidence="unknown",
        unknown_cost_confirmed=False,
    )
    assert not res_unknown.allowed
    assert res_unknown.requires_unknown_cost_confirmation

    # Add pricing profile and verify calculation + hard limit block
    svc.pricing.upsert_profile(
        provider_id="openai",
        provider_model_pattern="gpt-*",
        currency="USD",
        input_cost_per_million_tokens=500,
        output_cost_per_million_tokens=1500,
    )
    cost, currency, pid, confidence = svc.pricing.estimate_cost(
        provider_id="openai",
        provider_model_id="gpt-4o",
        input_tokens=1_000_000,
        output_tokens=1_000_000,
        provider_reported=True,
    )
    assert cost == 2000
    assert currency == "USD"
    assert pid is not None
    assert confidence == "calculated"

    res_over = svc.budgets.evaluate_request(
        provider_id="openai",
        provider_model_id="gpt-4o",
        estimated_cost_minor_units=cost,
        cost_confidence=confidence,
    )
    assert not res_over.allowed
    assert any("Hard daily budget limit exceeded" in r for r in res_over.blocked_reasons)


@pytest.mark.asyncio
async def test_emergency_stop_clears_leases_and_disables_external(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    svc = ProviderSecurityService(db_path)
    svc.state_controller.update_state(external_providers_enabled=True)
    svc.broker.activate_credential(
        provider_id="anthropic",
        secret_value="sk-ant-secret-value-1234567890",
        display_label="Anthropic",
    )
    assert svc.broker.get_secret("anthropic") is not None

    stop_res = svc.state_controller.trigger_emergency_stop()
    assert stop_res["cleared_leases"] == 1
    assert svc.broker.get_secret("anthropic") is None
    state = svc.state_controller.get_state()
    assert state.external_providers_enabled is False
    assert state.emergency_stopped is True


@pytest.mark.asyncio
async def test_provider_security_api_routes(tmp_path: Path) -> None:
    await _setup_db(tmp_path)
    token = "t" * 32
    settings = BackendSettings(
        host="127.0.0.1",
        port=0,
        auth_token=SecretStr(token),
        data_dir=str(tmp_path),
    )
    app = create_app(settings)
    headers = {"Authorization": f"Bearer {token}"}
    with TestClient(app, base_url="http://127.0.0.1") as client:
        # Activate lease
        r_act = client.post(
            "/api/v1/internal/provider-credentials/activate",
            headers=headers,
            json={
                "provider_id": "openai",
                "secret_value": "sk-test-api-route-secret-12345",
                "display_label": "OpenAI Test",
                "storage_mode": "os-encrypted",
            },
        )
        assert r_act.status_code == 200
        body = r_act.json()
        assert "sk-test-api-route-secret-12345" not in str(body)

        # Metadata list does not leak secret
        r_meta = client.get("/api/v1/provider-credentials/metadata", headers=headers)
        assert r_meta.status_code == 200
        assert len(r_meta.json()["items"]) == 1

        # Emergency stop
        r_stop = client.post("/api/v1/provider-security/emergency-stop", headers=headers)
        assert r_stop.status_code == 200
        assert r_stop.json()["state"]["emergency_stopped"] is True
        assert r_stop.json()["cleared_leases"] >= 1
