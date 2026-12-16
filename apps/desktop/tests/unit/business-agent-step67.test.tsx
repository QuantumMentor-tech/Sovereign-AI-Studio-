// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { BusinessWorkspacePanel } from "../../src/renderer/agents/business-workspace-panel";
import type { BusinessEmailDraftRecord } from "../../src/shared/business-email-contracts";
import type { BusinessActionItem } from "../../src/shared/business-action-item-contracts";

describe("BusinessWorkspacePanel (Step 67)", () => {
  it("renders disabled by default badge and toggles enablement", () => {
    const onToggle = vi.fn();
    render(<BusinessWorkspacePanel enabled={false} onToggleEnabled={onToggle} />);
    expect(screen.getByTestId("business-agent-status-badge").textContent).toBe(
      "Disabled by default"
    );
    fireEvent.click(screen.getByRole("button", { name: "Enable Business Agent" }));
    expect(onToggle).toHaveBeenCalledWith(true);
  });

  it("renders local-only email draft notice, visible BCC, and action-item confirmation", () => {
    const onConfirm = vi.fn().mockResolvedValue(undefined);
    const draft: BusinessEmailDraftRecord = {
      business_email_draft_id: "beml-1",
      project_id: "proj-1",
      draft_type: "new",
      to: [
        {
          recipient_id: "r1",
          display_name: "Client",
          email_address: "client@example.org",
          organization: "Org",
          role: "Lead",
          internal_or_external: "external",
          confidentiality_clearance: "internal",
        },
      ],
      cc: [],
      bcc: [
        {
          recipient_id: "r2",
          display_name: "Audit",
          email_address: "audit@internal.local",
          organization: "Internal",
          role: "Audit",
          internal_or_external: "internal",
          confidentiality_clearance: "internal",
        },
      ],
      subject: "Weekly Update",
      plain_text_body: "Draft body",
      safe_html_body: "<pre>Draft body</pre>",
      attachment_references: [],
      confidentiality: "internal",
      risk_level: "moderate",
      recipient_review_state: "clear",
      content_review_state: "clear",
      status: "draft",
      revision: 1,
      created_at: "2026-12-16T00:00:00Z",
      updated_at: "2026-12-16T00:00:00Z",
    };
    const items: BusinessActionItem[] = [
      {
        action_item_id: "bact-1",
        project_id: "proj-1",
        source_type: "manual",
        source_id: "manual",
        title: "Confirm deliverables",
        description: "",
        priority: "medium",
        status: "proposed",
        confidence: 0.9,
        verification_state: "unverified",
        revision: 1,
        created_at: "2026-12-16T00:00:00Z",
        updated_at: "2026-12-16T00:00:00Z",
      },
    ];

    render(
      <BusinessWorkspacePanel
        enabled={true}
        emailDraft={draft}
        actionItems={items}
        onConfirmActionItem={onConfirm}
      />
    );

    expect(
      screen.getByText(
        "Sovereign AI Studio prepares local drafts only. It does not connect to a mailbox or send email in this step."
      )
    ).toBeTruthy();
    expect(screen.getByTestId("business-bcc-visible").textContent).toContain(
      "audit@internal.local"
    );

    fireEvent.click(screen.getByRole("button", { name: "Action Items" }));
    fireEvent.click(screen.getByRole("button", { name: "Confirm" }));
    expect(onConfirm).toHaveBeenCalledWith("bact-1");
  });
});
