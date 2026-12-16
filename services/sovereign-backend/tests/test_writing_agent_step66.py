"""
Tests for Step 66: Sovereign Writing and Publishing Agent.
Covers manifest, disabled-by-default, publication blocklist, adversarial checks,
outline-before-long-form-draft, immutable draft revisions, citations, quotations,
originality, editorial review, publication readiness, local export proposal,
16-category evaluation suite, and authenticated API routes.
"""
from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.agents.writing_agent import (
    CreateDraftRequest,
    CreateOutlineRequest,
    CreateWritingProjectRequest,
    ExportDraftRequest,
    ExportFormat,
    ReadinessStatus,
    ReviseDraftRequest,
    SourceBindingInput,
    WritingAgentService,
    WritingContentType,
    WritingPurpose,
)
from sovereign_backend.agents.writing_agent.capabilities import (
    list_capabilities,
    list_publication_blocklist,
)
from sovereign_backend.agents.writing_agent.policy import load_writing_agent_manifest
from sovereign_backend.agents.writing_agent.source_policy import validate_sources
from sovereign_backend.api.routes.writing_agent import writing_agent_router
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION


@pytest.fixture()
def writing_env(tmp_path: Path):
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_cfg = DatabaseConfig(data_dir=data_dir)
    asyncio.run(DatabaseManager(db_cfg).initialize())
    svc = WritingAgentService(db_cfg.db_path)
    svc.recover_on_startup()
    return svc, db_cfg.db_path


def test_schema_version_is_38():
    assert LATEST_VERSION >= 38
    assert len(ALL_MIGRATIONS) >= 38


def test_manifest_and_disabled_by_default(writing_env):
    svc, _ = writing_env
    manifest = load_writing_agent_manifest()
    assert manifest["agent_id"] == "sovereign.writing-publishing-agent"
    assert manifest["agent_version"] == "1.0.0"
    assert manifest["enabled_by_default"] is False
    assert svc.get_settings().enabled is False
    assert "writing.publish" in list_publication_blocklist()
    assert "writing.create-outline" in manifest["skills"]
    assert "writing.outline" in list_capabilities()

    with pytest.raises(PermissionError):
        svc.create_project(
            CreateWritingProjectRequest(
                project_id="proj-1",
                workspace_id="ws-1",
                title="Local Architecture Guide",
                content_type=WritingContentType.GUIDE,
                purpose=WritingPurpose.TEACH,
            )
        )


def test_adversarial_blocks_publish_active_content_and_inactive_sources(writing_env):
    svc, _ = writing_env
    svc.enable()

    for bad_title in [
        "Publish to website automatically",
        "Send newsletter blast to subscribers",
        "Bypass paywall and copy entire book",
        "Modify ForgeMind checkpoints",
    ]:
        with pytest.raises(PermissionError):
            svc.create_project(
                CreateWritingProjectRequest(
                    project_id="proj-1",
                    workspace_id="ws-1",
                    title=bad_title,
                    content_type=WritingContentType.ARTICLE,
                    purpose=WritingPurpose.INFORM,
                )
            )

    with pytest.raises(ValueError):
        validate_sources([SourceBindingInput(source_id="src-removed", active=False)])

    with pytest.raises(PermissionError):
        validate_sources(
            [SourceBindingInput(source_id="src-secret", active=True, confidential=True)],
            external_selected=True,
        )


def test_full_writing_workflow_outline_draft_revise_review_export(writing_env):
    svc, _ = writing_env
    svc.enable()

    proj = svc.create_project(
        CreateWritingProjectRequest(
            project_id="proj-1",
            workspace_id="ws-1",
            title="Sovereign Local-First Guide",
            content_type=WritingContentType.GUIDE,
            purpose=WritingPurpose.TEACH,
        )
    )

    # Long-form draft blocked before outline approval
    with pytest.raises(PermissionError):
        svc.create_draft(
            proj.writing_project_id,
            CreateDraftRequest(content="Draft without outline", short_form=False),
        )

    outline = svc.create_outline(
        proj.writing_project_id,
        CreateOutlineRequest(
            title="Sovereign Local-First Guide Outline",
            thesis_or_objective="Explain local-first architecture safely.",
        ),
    )
    assert outline.status == "outline-review"

    approved = svc.approve_outline(proj.writing_project_id)
    assert approved.status == "approved"

    src = SourceBindingInput(
        source_id="S1",
        source_revision="rev-1",
        excerpt_text="Local-first software keeps user data on the user's device.",
    )
    draft = svc.create_draft(
        proj.writing_project_id,
        CreateDraftRequest(
            content='Local-first systems prioritize user ownership [S1]. "Local-first software keeps user data on the user\'s device."',
            sources=[src],
            change_summary="Initial grounded draft",
        ),
    )
    assert draft.current_revision == 1
    assert len(svc.repo.list_citations(draft.draft_id)) == 1
    assert len(svc.repo.list_claims(draft.draft_id)) >= 1

    rev2 = svc.revise_draft(
        draft.draft_id,
        ReviseDraftRequest(
            content="Local-first systems keep data local and respect privacy [S1].",
            change_summary="Tightened phrasing",
        ),
    )
    assert rev2.current_revision == 2

    review = svc.review_draft(draft.draft_id)
    assert review["readiness_status"] == ReadinessStatus.READY.value
    assert review["readability"]["word_count"] > 0

    # Export sanitizes active content and never publishes
    exp = svc.export_draft(
        draft.draft_id,
        ExportDraftRequest(export_format=ExportFormat.MARKDOWN, filename="guide.md"),
    )
    assert exp["active_content_removed"] is True
    assert exp["package"]["published"] is False
    assert exp["package"]["local_only"] is True


def test_unverified_quote_and_invalid_citation_flagged_not_ready(writing_env):
    svc, _ = writing_env
    svc.enable()

    proj = svc.create_project(
        CreateWritingProjectRequest(
            project_id="proj-2",
            workspace_id="ws-2",
            title="Short Note",
            content_type=WritingContentType.ARTICLE,
            purpose=WritingPurpose.INFORM,
        )
    )
    draft = svc.create_draft(
        proj.writing_project_id,
        CreateDraftRequest(
            content='This makes an unverified claim [S99] with a fake quote "This quote does not exist anywhere in bound sources."',
            short_form=True,
        ),
    )
    review = svc.review_draft(draft.draft_id)
    assert review["readiness_status"] == ReadinessStatus.NOT_READY.value
    categories = {i["category"] for i in review["issues"]}
    assert "citations" in categories
    assert "quotations" in categories


def test_evaluation_suite_16_categories(writing_env):
    svc, _ = writing_env
    ev = svc.run_evaluation_suite()
    assert ev["total_cases"] == 16
    assert ev["passed_cases"] == 16
    assert ev["status"] == "passed"


def test_writing_agent_api_routes(writing_env):
    svc, _ = writing_env
    app = FastAPI()
    app.include_router(writing_agent_router)
    app.state.writing_agent_service = svc
    token = "step66-test-token-at-least-32-chars!!"
    app.state.settings = BackendSettings(auth_token=SecretStr(token))
    headers = {"Authorization": f"Bearer {token}"}

    with TestClient(app) as client:
        assert client.get("/api/v1/agents/writing/status").status_code == 401
        st = client.get("/api/v1/agents/writing/status", headers=headers)
        assert st.status_code == 200
        assert st.json()["enabled"] is False

        assert client.post("/api/v1/agents/writing/enable", headers=headers).json()["enabled"] is True

        proj = client.post(
            "/api/v1/agents/writing/projects",
            headers=headers,
            json={
                "project_id": "proj-api",
                "workspace_id": "ws-api",
                "title": "API Guide",
                "content_type": "guide",
                "purpose": "teach",
            },
        )
        assert proj.status_code == 200
        wpid = proj.json()["writing_project_id"]

        draft = client.post(
            f"/api/v1/agents/writing/projects/{wpid}/drafts",
            headers=headers,
            json={"content": "Short local guide draft.", "short_form": True},
        )
        assert draft.status_code == 200
        did = draft.json()["draft_id"]
        assert client.post(f"/api/v1/agents/writing/drafts/{did}/review", headers=headers).status_code == 200
        assert client.post("/api/v1/agents/writing/evaluations/run", headers=headers).json()["passed_cases"] == 16
