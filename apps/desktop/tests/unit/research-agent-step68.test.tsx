// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { ResearchWorkspacePanel } from "../../src/renderer/agents/research-workspace-panel";
import type { ResearchSourceRecord } from "../../src/shared/research-source-contracts";

describe("ResearchWorkspacePanel (Step 68)", () => {
  it("renders disabled by default badge and toggles enablement", () => {
    const onToggle = vi.fn();
    render(<ResearchWorkspacePanel enabled={false} onToggleEnabled={onToggle} />);
    expect(screen.getByTestId("research-agent-status-badge").textContent).toBe(
      "Disabled by default"
    );
    fireEvent.click(screen.getByRole("button", { name: "Enable Research Agent" }));
    expect(onToggle).toHaveBeenCalledWith(true);
  });

  it("renders source quality dimensions and accept/reject controls", () => {
    const onAccept = vi.fn().mockResolvedValue(undefined);
    const onReject = vi.fn().mockResolvedValue(undefined);
    const sources: ResearchSourceRecord[] = [
      {
        research_source_id: "rsrc-1",
        research_project_id: "rproj-1",
        source_type: "local_knowledge",
        source_category: "user-provided",
        title: "Local Collection (coll-1)",
        publisher: "Local Knowledge",
        authors: [],
        source_revision: "rev-1",
        quality_dimensions: {
          authority: "acceptable",
          evidence_quality: "acceptable",
        },
        freshness_state: "stable",
        access_state: "available",
        status: "validated",
        warnings: [],
      },
    ];

    render(
      <ResearchWorkspacePanel
        enabled={true}
        sources={sources}
        onAcceptSource={onAccept}
        onRejectSource={onReject}
      />
    );

    fireEvent.click(screen.getByRole("button", { name: "Source Review" }));
    expect(screen.getByText(/Authority: acceptable/)).toBeTruthy();

    fireEvent.click(screen.getByRole("button", { name: "Accept Source" }));
    expect(onAccept).toHaveBeenCalledWith("rsrc-1");

    fireEvent.click(screen.getByRole("button", { name: "Reject Source" }));
    expect(onReject).toHaveBeenCalledWith("rsrc-1");
  });
});
