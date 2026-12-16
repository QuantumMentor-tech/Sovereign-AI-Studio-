// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { WritingStudioPanel } from "../../src/renderer/agents/writing-studio-panel";
import type { DraftRecord } from "../../src/shared/writing-draft-contracts";
import type { WritingProjectRecord } from "../../src/shared/writing-project-contracts";

describe("WritingStudioPanel (Step 66)", () => {
  it("renders disabled by default badge and toggles enablement", () => {
    const onToggle = vi.fn();
    render(<WritingStudioPanel enabled={false} onToggleEnabled={onToggle} />);
    expect(screen.getByTestId("writing-agent-status-badge").textContent).toBe(
      "Disabled by default"
    );
    fireEvent.click(screen.getByRole("button", { name: "Enable Writing Agent" }));
    expect(onToggle).toHaveBeenCalledWith(true);
  });

  it("renders local-only export notice without publish or send controls", () => {
    const onExport = vi.fn().mockResolvedValue(undefined);
    const project: WritingProjectRecord = {
      writing_project_id: "wproj-1",
      project_id: "proj-1",
      workspace_id: "ws-1",
      title: "Local Guide",
      content_type: "guide",
      purpose: "teach",
      language: "en",
      status: "drafting",
      target_length: 1000,
      source_policy: "explicit_only",
      citation_policy: "inline-source-labels",
      revision: 1,
      created_at: "2026-12-16T00:00:00Z",
      updated_at: "2026-12-16T00:00:00Z",
    };
    const draft: DraftRecord = {
      draft_id: "wdraft-1",
      writing_project_id: "wproj-1",
      current_revision: 1,
      status: "drafting",
      content: "Local draft content",
      content_digest: "abc",
      change_summary: "Initial",
      editorial_state: "pending",
      citation_state: "pending",
      originality_state: "low-overlap",
      created_at: "2026-12-16T00:00:00Z",
      updated_at: "2026-12-16T00:00:00Z",
    };

    render(
      <WritingStudioPanel
        enabled={true}
        project={project}
        draft={draft}
        onExportDraft={onExport}
      />
    );

    fireEvent.click(screen.getByRole("button", { name: "Export" }));
    expect(
      screen.getByText(
        "This step prepares local publication-ready files. It does not publish, post, upload, or send them."
      )
    ).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: "Propose Local Export" }));
    expect(onExport).toHaveBeenCalledWith("wdraft-1");
  });
});
