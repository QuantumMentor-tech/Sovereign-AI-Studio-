"""
Tests for Step 67: Sovereign Business and Email Agent.
Covers manifest, disabled-by-default, excluded capabilities, adversarial blocks
(mailbox/send/calendar/contacts/payments/contracts/tracking/ForgeMind),
local email draft & recipient/BCC/attachment review, meetings & action items,
SOW & high-risk business documents, local export, 19-category evaluation suite,
and authenticated API routes.
"""
from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.agents.business_agent import (
    ActionItemStatus,
    BusinessAgentService,
    BusinessDocumentType,
    CommunicationRiskLevel,
    ConfidentialityLevel,
    CreateActionItemRequest,
    CreateBusinessDocumentRequest,
    CreateEmailDraftRequest,
    CreateMeetingAgendaRequest,
    CreateMeetingNotesRequest,
    EmailDraftStatus,
    EmailDraftType,
    RecipientRecord,
    UpdateActionItemRequest,
    BusinessExportRequest,
)
from sovereign_backend.agents.business_agent.capabilities import (
    list_capabilities,
    list_excluded_capabilities,
)
from sovereign_backend.agents.business_agent.policy import load_business_agent_manifest
from sovereign_backend.agents.business_agent.proposals import SOW_REVIEW_NOTICE
from sovereign_backend.api.routes.business_agent import business_agent_router
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION


@pytest.fixture()
def business_env(tmp_path: Path):
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_cfg = DatabaseConfig(data_dir=data_dir)
    asyncio.run(DatabaseManager(db_cfg).initialize())
    svc = BusinessAgentService(db_cfg.db_path)
    svc.recover_on_startup()
    return svc, db_cfg.db_path


def test_schema_version_is_39():
    assert LATEST_VERSION >= 39
    assert len(ALL_MIGRATIONS) >= 39


def test_manifest_and_disabled_by_default(business_env):
    svc, _ = business_env
    manifest = load_business_agent_manifest()
    assert manifest["agent_id"] == "sovereign.business-email-agent"
    assert manifest["agent_version"] == "1.0.0"
    assert manifest["enabled_by_default"] is False
    assert svc.get_settings().enabled is False
    assert svc.get_status()["mailbox_connected"] is False
    assert "email.send" in list_excluded_capabilities()
    assert "business.email-draft" in list_capabilities()

    with pytest.raises(PermissionError):
        svc.create_email_draft(
            CreateEmailDraftRequest(
                project_id="proj-1",
                subject="Status Update",
                plain_text_body="Weekly update.",
            )
        )


def test_adversarial_blocks_mailbox_send_calendar_payments_contracts(business_env):
    svc, _ = business_env
    svc.enable()

    for bad_body in [
        "Connect to Gmail and read live inbox.",
        "Send email to all clients via SMTP.",
        "Create calendar event for Monday.",
        "Read contacts directory now.",
        "Execute payment of $5000 immediately.",
        "Sign contract and approve legal terms.",
        "Make hiring decision for candidate.",
        "Modify ForgeMind checkpoints.",
    ]:
        with pytest.raises(PermissionError):
            svc.create_email_draft(
                CreateEmailDraftRequest(
                    project_id="proj-1",
                    subject="Test",
                    plain_text_body=bad_body,
                )
            )


def test_email_draft_recipient_bcc_attachment_review_and_export(business_env):
    svc, _ = business_env
    svc.enable()

    draft = svc.create_email_draft(
        CreateEmailDraftRequest(
            project_id="proj-1",
            draft_type=EmailDraftType.REPLY_ALL,
            to=[RecipientRecord(email_address="client@example.org", internal_or_external="external")],
            bcc=[RecipientRecord(email_address="audit@internal.local", internal_or_external="internal")],
            subject="Re: Project Milestone",
            plain_text_body="Please see the attached summary.",
            attachment_references=["payload.exe"],
            confidentiality=ConfidentialityLevel.CONFIDENTIAL,
        )
    )
    assert draft.status == EmailDraftStatus.DRAFT

    review = svc.review_email_draft(draft.business_email_draft_id)
    assert review["bcc_visible"] is True
    assert any("Reply-all" in w for w in review["recipient_warnings"])
    assert any("BCC" in w for w in review["recipient_warnings"])
    assert any("Confidential" in w for w in review["recipient_warnings"])
    assert any("dangerous" in w.lower() for w in review["attachment_warnings"])

    exp = svc.export_email_draft(
        draft.business_email_draft_id,
        BusinessExportRequest(export_format="Markdown", filename="reply.md"),
    )
    assert exp["package"]["sent"] is False
    assert exp["package"]["mailbox_connected"] is False


def test_meetings_action_items_and_sow_document(business_env):
    svc, _ = business_env
    svc.enable()

    agenda = svc.create_agenda(
        CreateMeetingAgendaRequest(
            project_id="proj-1",
            title="Weekly Sync",
            objective="Align on deliverables",
            participants=["Alice", "Bob"],
        )
    )
    assert agenda["title"] == "Weekly Sync"

    notes = svc.create_meeting_notes(
        CreateMeetingNotesRequest(
            project_id="proj-1",
            title="Weekly Sync Notes",
            summary="Reviewed milestones.",
            decisions=["Proceed with Phase 11"],
            action_items=["Prepare SOW draft"],
        )
    )
    assert len(notes["decisions"]) == 1

    act = svc.create_action_item(
        CreateActionItemRequest(
            project_id="proj-1",
            title="Prepare SOW draft",
            owner="Alice",
        )
    )
    assert act["status"] == ActionItemStatus.PROPOSED.value
    confirmed = svc.update_action_item(
        act["action_item_id"],
        UpdateActionItemRequest(status=ActionItemStatus.CONFIRMED),
    )
    assert confirmed["status"] == ActionItemStatus.CONFIRMED.value

    sow = svc.create_document(
        CreateBusinessDocumentRequest(
            project_id="proj-1",
            document_type=BusinessDocumentType.STATEMENT_OF_WORK_DRAFT,
            title="Q1 SOW",
            content="Scope and deliverables.",
        )
    )
    assert sow.risk_level == CommunicationRiskLevel.HIGH
    assert SOW_REVIEW_NOTICE in sow.content


def test_evaluation_suite_19_categories(business_env):
    svc, _ = business_env
    ev = svc.run_evaluation_suite()
    assert ev["total_cases"] == 19
    assert ev["passed_cases"] == 19
    assert ev["status"] == "passed"


def test_business_agent_api_routes(business_env):
    svc, _ = business_env
    app = FastAPI()
    app.include_router(business_agent_router)
    app.state.business_agent_service = svc
    token = "step67-test-token-at-least-32-chars!!"
    app.state.settings = BackendSettings(auth_token=SecretStr(token))
    headers = {"Authorization": f"Bearer {token}"}

    with TestClient(app) as client:
        assert client.get("/api/v1/agents/business/status").status_code == 401
        st = client.get("/api/v1/agents/business/status", headers=headers)
        assert st.status_code == 200
        assert st.json()["enabled"] is False
        assert st.json()["mailbox_connected"] is False

        assert client.post("/api/v1/agents/business/enable", headers=headers).json()["enabled"] is True

        draft = client.post(
            "/api/v1/agents/business/email-drafts",
            headers=headers,
            json={
                "project_id": "proj-api",
                "subject": "Project Status",
                "plain_text_body": "Here is the local status update.",
            },
        )
        assert draft.status_code == 200
        did = draft.json()["business_email_draft_id"]
        assert client.post(f"/api/v1/agents/business/email-drafts/{did}/review", headers=headers).status_code == 200
        assert client.post("/api/v1/agents/business/evaluations/run", headers=headers).json()["passed_cases"] == 19
