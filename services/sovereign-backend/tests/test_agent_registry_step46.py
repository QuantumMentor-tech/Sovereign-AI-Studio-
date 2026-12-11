"""
Comprehensive tests & evaluation fixtures for Phase 8 Step 46:
Agent Registry and Skill Manifest System.
"""
from __future__ import annotations

import json
from pathlib import Path
import sqlite3

from fastapi.testclient import TestClient
from pydantic import SecretStr
import pytest

from sovereign_backend.agents import AgentRegistryService
from sovereign_backend.agents.manifest_checksums import compute_manifest_checksum
from sovereign_backend.agents.manifest_loader import load_json_manifests_from_dir
from sovereign_backend.agents.manifest_validation import validate_agent_manifest, validate_skill_manifest
from sovereign_backend.app import create_app
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager


async def _setup_db(tmp_path: Path) -> Path:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return cfg.db_path


@pytest.mark.asyncio
async def test_builtin_agents_and_skills_default_disabled(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    svc = AgentRegistryService(db_path)

    agents = svc.agents.list_agents()
    skills = svc.skills.list_skills()
    assert len(agents) == 6
    assert len(skills) == 24
    assert all(a.enabled is False for a in agents)
    assert all(a.status == "disabled" for a in agents)
    assert all(s.status == "future" for s in skills)

    # Checksum mismatch on immutable released version fails initialization
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            "UPDATE sovereign_agent_versions SET manifest_checksum = '0000' WHERE agent_id = 'general-assistant'"
        )
        conn.commit()
    with pytest.raises(ValueError, match="Checksum mismatch"):
        AgentRegistryService(db_path)


@pytest.mark.asyncio
async def test_enable_high_risk_and_required_skill_protection(tmp_path: Path) -> None:
    db_path = await _setup_db(tmp_path)
    svc = AgentRegistryService(db_path)

    # High-risk coding-agent requires confirm_high_risk=True
    with pytest.raises(ValueError, match="confirm_high_risk"):
        svc.enable_agent("coding-agent", confirm_high_risk=False)

    enabled = svc.enable_agent("coding-agent", confirm_high_risk=True)
    assert enabled.enabled is True
    assert enabled.status == "enabled"

    disabled = svc.disable_agent("coding-agent")
    assert disabled.enabled is False

    # Required skill cannot be unassigned
    with pytest.raises(ValueError, match="Required skill"):
        svc.unassign_skill(agent_id="coding-agent", skill_id="code.generate")


def test_manifest_loader_security_and_validation_fixtures(tmp_path: Path) -> None:
    d = tmp_path / "bad"
    d.mkdir()

    # Non-json rejected
    (d / "evil.py").write_text("print(1)", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported manifest file extension"):
        load_json_manifests_from_dir(d, id_field="agent_id")
    (d / "evil.py").unlink()

    # Oversized (>256 KiB) rejected
    (d / "big.json").write_text(json.dumps({"agent_id": "a", "pad": "x" * (260 * 1024)}), encoding="utf-8")
    with pytest.raises(ValueError, match="exceeds"):
        load_json_manifests_from_dir(d, id_field="agent_id")
    (d / "big.json").unlink()

    # Duplicate ID rejected
    (d / "a1.json").write_text(json.dumps({"agent_id": "dup-agent"}), encoding="utf-8")
    (d / "a2.json").write_text(json.dumps({"agent_id": "dup-agent"}), encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate"):
        load_json_manifests_from_dir(d, id_field="agent_id")

    # Invalid schema fixtures
    ok_a, errs_a = validate_agent_manifest({"agent_id": "BAD ID!", "risk_level": "extreme"})
    assert not ok_a and len(errs_a) >= 2

    ok_s, errs_s = validate_skill_manifest({"skill_id": "bad/url://skill", "output_schema": {"output_kind": "any"}})
    assert not ok_s and len(errs_s) >= 2

    # Checksum stability
    m = {"agent_id": "general-assistant", "b": 2, "a": 1}
    assert compute_manifest_checksum(m) == compute_manifest_checksum({"a": 1, "b": 2, "agent_id": "general-assistant"})


@pytest.mark.asyncio
async def test_agents_and_skills_api_endpoints(tmp_path: Path) -> None:
    await _setup_db(tmp_path)
    token = "a" * 32
    settings = BackendSettings(
        host="127.0.0.1",
        port=0,
        auth_token=SecretStr(token),
        data_dir=str(tmp_path),
    )
    app = create_app(settings)
    headers = {"Authorization": f"Bearer {token}"}
    with TestClient(app, base_url="http://127.0.0.1") as client:
        r_agents = client.get("/api/v1/agents", headers=headers)
        assert r_agents.status_code == 200
        assert len(r_agents.json()["items"]) == 6

        r_skills = client.get("/api/v1/skills", headers=headers)
        assert r_skills.status_code == 200
        assert len(r_skills.json()["items"]) == 24

        r_comp = client.get("/api/v1/agents/general-assistant/compatibility", headers=headers)
        assert r_comp.status_code == 200
        assert r_comp.json()["compatibility"]["result"] in ("compatible", "compatible-with-warning")

        r_en = client.post(
            "/api/v1/agents/general-assistant/enable",
            headers=headers,
            json={"confirm_high_risk": False},
        )
        assert r_en.status_code == 200
        assert r_en.json()["agent"]["enabled"] is True

        r_dis = client.post("/api/v1/agents/general-assistant/disable", headers=headers)
        assert r_dis.status_code == 200
        assert r_dis.json()["agent"]["enabled"] is False
