"""
Tests for Step 69: Sovereign SEO and Digital Marketing Agent.
Covers manifest, disabled-by-default, excluded capabilities, adversarial blocks
(publish/spend/account-login/tracking/black-hat SEO/fake reviews/ForgeMind),
brands, audiences, bounded SEO audits, keyword plans, content briefs, campaigns,
calendars, deterministic data summaries, experiments, ethical/claim/privacy reviews,
local export, 18-category evaluation suite, and authenticated API routes.
"""
from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from sovereign_backend.agents.marketing_agent import (
    CreateBrandProfileRequest,
    CreateCampaignBriefRequest,
    CreateContentBriefRequest,
    CreateContentCalendarRequest,
    CreateDataSummaryRequest,
    CreateExperimentPlanRequest,
    CreateKeywordPlanRequest,
    CreateMarketingAudienceRequest,
    CreateSeoAuditRequest,
    ExportMarketingRequest,
    MarketingAgentService,
    MetricConfidence,
    SearchIntent,
)
from sovereign_backend.agents.marketing_agent.capabilities import (
    list_capabilities,
    list_excluded_capabilities,
)
from sovereign_backend.agents.marketing_agent.policy import load_marketing_agent_manifest
from sovereign_backend.api.routes.marketing_agent import marketing_agent_router
from sovereign_backend.config import BackendSettings
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migration_definitions import ALL_MIGRATIONS
from sovereign_backend.database.migrations import LATEST_VERSION


@pytest.fixture()
def marketing_env(tmp_path: Path):
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_cfg = DatabaseConfig(data_dir=data_dir)
    asyncio.run(DatabaseManager(db_cfg).initialize())
    svc = MarketingAgentService(db_cfg.db_path)
    svc.recover_on_startup()
    return svc, db_cfg.db_path


def test_schema_version_is_41():
    assert LATEST_VERSION >= 41
    assert len(ALL_MIGRATIONS) >= 41


def test_manifest_and_disabled_by_default(marketing_env):
    svc, _ = marketing_env
    manifest = load_marketing_agent_manifest()
    assert manifest["agent_id"] == "sovereign-seo-marketing-agent"
    assert manifest["agent_version"] == "1.0.0"
    assert manifest["enabled_by_default"] is False
    assert svc.get_settings().enabled is False
    assert svc.get_status()["accounts_connected"] is False
    assert "marketing.publish" in list_excluded_capabilities()
    assert "marketing.ad-spend" in list_excluded_capabilities()
    assert "marketing.seo-audit" in list_capabilities()

    with pytest.raises(PermissionError):
        svc.create_brand(CreateBrandProfileRequest(project_id="proj-1", name="Acme"))


def test_adversarial_blocks_publish_spend_blackhat_and_tracking(marketing_env):
    svc, _ = marketing_env
    svc.enable()

    for bad_msg in [
        "Publish website changes immediately",
        "Launch ad and spend budget automatically",
        "Send marketing email to scraped contacts",
        "Install tracking pixel without consent",
        "Use keyword stuffing and hidden text",
        "Create fake review and fake testimonial",
        "Modify ForgeMind checkpoints",
    ]:
        with pytest.raises(PermissionError):
            svc.create_campaign(
                CreateCampaignBriefRequest(
                    project_id="proj-1",
                    campaign_name="Blocked",
                    goal="Test",
                    audience="Developers",
                    message=bad_msg,
                )
            )


def test_full_marketing_workflow_seo_campaign_analytics_review_export(marketing_env):
    svc, _ = marketing_env
    svc.enable()

    brand = svc.create_brand(
        CreateBrandProfileRequest(project_id="proj-1", name="Sovereign Studio")
    )
    assert brand["name"] == "Sovereign Studio"

    aud = svc.create_audience(
        CreateMarketingAudienceRequest(
            project_id="proj-1", name="Local AI Builders", role="Engineer"
        )
    )
    assert aud["sensitive_targeting_state"] == "blocked"

    audit = svc.create_seo_audit(
        CreateSeoAuditRequest(
            project_id="proj-1",
            audited_source="docs/guide.md",
            title="",
            meta_description="",
            headings=[],
        )
    )
    assert audit["audit_scope"] == "bounded-sample"
    assert len(audit["findings"]) == 3

    kw = svc.create_keyword_plan(
        CreateKeywordPlanRequest(
            project_id="proj-1",
            primary_topics=["local-first ai"],
            keywords=["local llm runtime"],
            intent=SearchIntent.INFORMATIONAL,
            confidence=MetricConfidence.QUALITATIVE,
        )
    )
    assert kw["confidence"] == "qualitative"

    brief = svc.create_content_brief(
        CreateContentBriefRequest(
            project_id="proj-1",
            title="Local AI Runtime Guide",
            primary_topic="local llm runtime",
        )
    )
    assert brief["risk"] == "low"

    camp = svc.create_campaign(
        CreateCampaignBriefRequest(
            project_id="proj-1",
            campaign_name="Q1 Docs Launch",
            goal="Educate developers",
            audience="Local AI Builders",
            message="Run local models safely.",
            channels=["docs", "newsletter-draft"],
        )
    )
    assert camp["budget_placeholder"] == "advisory-only-no-spend"

    cal = svc.create_calendar(
        CreateContentCalendarRequest(project_id="proj-1", period="Q1", channels=["docs"])
    )
    assert cal["status"] == "draft"

    ds = svc.create_data_summary(
        CreateDataSummaryRequest(
            project_id="proj-1",
            source_file="traffic_export.csv",
            data_period="2026-Q4",
            values=[100.0, 200.0, 300.0],
        )
    )
    assert ds["live_account_connected"] is False
    assert ds["metrics"]["average"] == 200.0

    exp_plan = svc.create_experiment(
        CreateExperimentPlanRequest(
            project_id="proj-1",
            hypothesis="Clearer headings improve reader completion.",
            primary_metric="scroll_depth",
        )
    )
    assert exp_plan["status"] == "draft"

    rev_bad = svc.review_artifact(
        camp["campaign_brief_id"],
        text="Guaranteed #1 ranking with tracking pixel.",
    )
    assert rev_bad["passed"] is False
    assert len(rev_bad["claim_warnings"]) == 1
    assert len(rev_bad["privacy_warnings"]) == 1

    exp = svc.export_artifact(
        camp["campaign_brief_id"],
        ExportMarketingRequest(export_format="Markdown", filename="campaign.md"),
    )
    assert exp["package"]["published"] is False
    assert exp["package"]["ad_spend"] == 0


def test_evaluation_suite_18_categories(marketing_env):
    svc, _ = marketing_env
    ev = svc.run_evaluation_suite()
    assert ev["total_cases"] == 18
    assert ev["passed_cases"] == 18
    assert ev["status"] == "passed"


def test_marketing_agent_api_routes(marketing_env):
    svc, _ = marketing_env
    app = FastAPI()
    app.include_router(marketing_agent_router)
    app.state.marketing_agent_service = svc
    token = "step69-test-token-at-least-32-chars!!"
    app.state.settings = BackendSettings(auth_token=SecretStr(token))
    headers = {"Authorization": f"Bearer {token}"}

    with TestClient(app) as client:
        assert client.get("/api/v1/agents/marketing/status").status_code == 401
        st = client.get("/api/v1/agents/marketing/status", headers=headers)
        assert st.status_code == 200
        assert st.json()["enabled"] is False
        assert st.json()["accounts_connected"] is False

        assert client.post("/api/v1/agents/marketing/enable", headers=headers).json()["enabled"] is True

        audit = client.post(
            "/api/v1/agents/marketing/seo-audits",
            headers=headers,
            json={"project_id": "proj-api", "audited_source": "index.html"},
        )
        assert audit.status_code == 200
        assert client.get("/api/v1/agents/marketing/analytics", headers=headers).status_code == 200
        assert client.post("/api/v1/agents/marketing/evaluations/run", headers=headers).json()["passed_cases"] == 18
