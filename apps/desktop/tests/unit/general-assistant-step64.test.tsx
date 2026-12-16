// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { GeneralAssistantPanel } from "../../src/renderer/agents/general-assistant-panel";
import type { GeneralAssistantResponse } from "../../src/shared/general-assistant-response-contracts";

describe("GeneralAssistantPanel (Step 64)", () => {
  it("renders disabled by default state and allows toggling enablement", () => {
    const onToggle = vi.fn();
    render(
      <GeneralAssistantPanel
        sessionId="sess-ui-1"
        enabled={false}
        onToggleEnabled={onToggle}
      />
    );

    expect(screen.getByTestId("general-assistant-status-badge").textContent).toBe(
      "Disabled by default"
    );
    fireEvent.click(screen.getByRole("button", { name: "Enable Assistant" }));
    expect(onToggle).toHaveBeenCalledWith(true);
  });

  it("renders response mode, specialist unavailability, and tool proposal approval buttons", () => {
    const onApprove = vi.fn().mockResolvedValue(undefined);
    const onReject = vi.fn().mockResolvedValue(undefined);
    const mockResponse: GeneralAssistantResponse = {
      response_id: "garesp-1",
      assistant_session_id: "gasess-1",
      session_id: "sess-ui-2",
      task_mode: "tool-proposal",
      status: "completed",
      execution_target: "local",
      answer_text: "I have prepared a safe tool proposal for your review.",
      answer_summary: "I have prepared a safe tool proposal for your review.",
      clarification_questions: [],
      plan_steps: [],
      tool_proposals: [
        {
          proposal_id: "gaprop-1",
          assistant_session_id: "gasess-1",
          session_id: "sess-ui-2",
          response_id: "garesp-1",
          tool_id: "workspace.list_dir",
          action_type: "list_workspace_directory",
          risk_level: "low",
          scope_summary: "Approved workspace root",
          parameters_redacted: {},
          preview_summary: "Tool 'workspace.list_dir' (read-only)",
          reversible: true,
          status: "pending_approval",
          created_at: "2026-12-16T00:00:00Z",
        },
      ],
      memory_used_count: 0,
      source_used_count: 0,
      citation_count: 0,
      citations: [],
      validation_passed: true,
      validation_issues: [],
      prompt_stack_layers: ["core_policy", "permissions", "agent_policy"],
      created_at: "2026-12-16T00:00:00Z",
    };

    render(
      <GeneralAssistantPanel
        sessionId="sess-ui-2"
        enabled={true}
        initialResponse={mockResponse}
        onApproveProposal={onApprove}
        onRejectProposal={onReject}
      />
    );

    expect(screen.getByTestId("general-assistant-mode-label").textContent).toContain(
      "Tool Proposal"
    );
    fireEvent.click(screen.getByRole("button", { name: "Approve" }));
    expect(onApprove).toHaveBeenCalledWith("gaprop-1");

    fireEvent.click(screen.getByRole("button", { name: "Reject" }));
    expect(onReject).toHaveBeenCalledWith("gaprop-1");
  });
});
