// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { MarketingWorkspacePanel } from "../../src/renderer/agents/marketing-workspace-panel";
import type { MarketingCampaignBrief } from "../../src/shared/marketing-campaign-contracts";
import type { SeoAuditRecord } from "../../src/shared/seo-audit-contracts";

describe("MarketingWorkspacePanel (Step 69)", () => {
  it("renders disabled by default badge and toggles enablement", () => {
    const onToggle = vi.fn();
    render(<MarketingWorkspacePanel enabled={false} onToggleEnabled={onToggle} />);
    expect(screen.getByTestId("marketing-agent-status-badge").textContent).toBe(
      "Disabled by default"
    );
    fireEvent.click(screen.getByRole("button", { name: "Enable Marketing Agent" }));
    expect(onToggle).toHaveBeenCalledWith(true);
  });

  it("renders bounded SEO audit and no-launch/no-spend campaign notice", () => {
    const seoAudit: SeoAuditRecord = {
      audit_id: "mseo-1",
      project_id: "proj-1",
      audited_source: "docs/guide.md",
      audit_scope: "bounded-sample",
      pages_reviewed: 1,
      crawl_limitations: "Bounded sample only; no unrestricted crawl performed.",
      status: "completed",
      findings: [
        {
          finding_id: "mfind-1",
          audit_id: "mseo-1",
          category: "title",
          severity: "high",
          description: "Page title is missing in audited sample.",
          recommendation: "Add descriptive title.",
        },
      ],
      created_at: "2026-12-16T00:00:00Z",
    };
    const campaign: MarketingCampaignBrief = {
      campaign_brief_id: "mcamp-1",
      project_id: "proj-1",
      campaign_name: "Q1 Docs Launch",
      goal: "Educate",
      audience: "Builders",
      message: "Local-first AI",
      channels: ["docs"],
      budget_placeholder: "advisory-only-no-spend",
      consent_requirements: "explicit-consent-required",
      risk: "moderate",
      revision: 1,
      created_at: "2026-12-16T00:00:00Z",
    };

    render(
      <MarketingWorkspacePanel
        enabled={true}
        seoAudit={seoAudit}
        campaign={campaign}
      />
    );

    expect(screen.getByText(/bounded-sample/)).toBeTruthy();

    fireEvent.click(screen.getByRole("button", { name: "Campaigns" }));
    expect(
      screen.getByText(
        "Sovereign AI Studio prepares campaign plans and drafts only. It does not launch campaigns, purchase ads, publish posts, or send messages."
      )
    ).toBeTruthy();
  });
});
