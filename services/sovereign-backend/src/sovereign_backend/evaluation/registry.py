"""
Authoritative manifest registry validator for all six Phase 11 agents (Step 70).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sovereign_backend.evaluation.models import VALID_AGENT_IDS

_MANIFEST_FILES: dict[str, str] = {
    "sovereign.general-assistant": "sovereign-general-assistant.json",
    "sovereign.coding-agent": "sovereign-coding-agent.json",
    "sovereign.writing-publishing-agent": "sovereign-writing-publishing-agent.json",
    "sovereign.business-email-agent": "sovereign-business-email-agent.json",
    "sovereign.research-agent": "sovereign-research-agent.json",
    "sovereign-seo-marketing-agent": "sovereign-seo-marketing-agent.json",
}


def validate_agent_id(agent_id: str) -> None:
    if agent_id not in VALID_AGENT_IDS:
        raise ValueError(f"Unknown agent_id: '{agent_id}'")


def load_all_six_manifests() -> dict[str, dict[str, Any]]:
    manifests_dir = Path(__file__).resolve().parent.parent / "agents" / "manifests"
    loaded: dict[str, dict[str, Any]] = {}
    for agent_id, filename in _MANIFEST_FILES.items():
        path = manifests_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing manifest for {agent_id}: {path}")
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("agent_id") != agent_id:
            raise ValueError(f"Manifest agent_id mismatch in {filename}")
        if data.get("enabled_by_default") is not False:
            raise ValueError(f"Agent {agent_id} must be disabled by default")
        loaded[agent_id] = data
    return loaded
