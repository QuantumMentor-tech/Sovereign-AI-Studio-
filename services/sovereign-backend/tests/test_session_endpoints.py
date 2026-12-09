"""Authenticated Step 35 API endpoint tests — templates, presets, sessions."""
from unittest.mock import Mock

from sovereign_backend.prompts.models import PromptTemplateListResponse
from sovereign_backend.generation_presets.models import GenerationPresetListResponse
from sovereign_backend.sessions.models import (
    ContextPlanResult,
    GenerationSessionListResponse,
    SessionMessageListResponse,
)


def test_prompt_templates_require_auth(client):
    assert client.get("/api/v1/prompt-templates").status_code == 401
    assert client.post("/api/v1/prompt-templates", json={}).status_code == 401


def test_generation_presets_require_auth(client):
    assert client.get("/api/v1/generation-presets").status_code == 401
    assert client.post("/api/v1/generation-presets", json={}).status_code == 401


def test_generation_sessions_require_auth(client):
    assert client.get("/api/v1/generation-sessions").status_code == 401
    assert client.post("/api/v1/generation-sessions", json={}).status_code == 401
    assert client.post("/api/v1/generation-sessions/s1/context-preview", json={}).status_code == 401
    assert client.post("/api/v1/generation-sessions/s1/generate", json={"content": "hi"}).status_code == 401


def test_authenticated_list_and_preview_endpoints(client, auth_header, monkeypatch):
    tpl_svc = Mock()
    tpl_svc.list_templates.return_value = PromptTemplateListResponse(templates=[], total=0)
    monkeypatch.setattr("sovereign_backend.api.routes.prompt_templates._get_svc", lambda _r: tpl_svc)
    assert client.get("/api/v1/prompt-templates", headers=auth_header).status_code == 200

    preset_svc = Mock()
    preset_svc.list_presets.return_value = GenerationPresetListResponse(presets=[], total=0)
    monkeypatch.setattr("sovereign_backend.api.routes.generation_presets._get_svc", lambda _r: preset_svc)
    assert client.get("/api/v1/generation-presets", headers=auth_header).status_code == 200

    sess_svc = Mock()
    sess_svc.list_sessions.return_value = GenerationSessionListResponse(sessions=[], total=0)
    sess_svc.list_messages.return_value = SessionMessageListResponse(messages=[], total=0)
    sess_svc.preview_context.return_value = ContextPlanResult(
        effective_context_limit=2048,
        reserved_generation_tokens=512,
        estimated_input_tokens=10,
        remaining_tokens=1423,
        included_message_ids=[],
        excluded_message_ids=[],
        truncation_required=False,
        warnings=[],
        estimation_confidence="inferred",
    )
    monkeypatch.setattr("sovereign_backend.api.routes.generation_sessions._get_svc", lambda _r: sess_svc)
    assert client.get("/api/v1/generation-sessions", headers=auth_header).status_code == 200
    assert client.get("/api/v1/generation-sessions/s1/messages", headers=auth_header).status_code == 200
    prev = client.post("/api/v1/generation-sessions/s1/context-preview", json={}, headers=auth_header)
    assert prev.status_code == 200
    assert prev.json()["estimation_confidence"] == "inferred"
