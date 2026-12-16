// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { CodingAgentPanel } from "../../src/renderer/agents/coding-agent-panel";
import type { CodingTaskRecord } from "../../src/shared/coding-agent-contracts";
import type { CodingPlanRecord } from "../../src/shared/coding-plan-contracts";
import type { CodingChangeItem } from "../../src/shared/coding-change-contracts";

describe("CodingAgentPanel (Step 65)", () => {
  it("renders disabled by default badge and toggles enablement", () => {
    const onToggle = vi.fn();
    render(<CodingAgentPanel enabled={false} onToggleEnabled={onToggle} />);
    expect(screen.getByTestId("coding-agent-status-badge").textContent).toBe(
      "Disabled by default"
    );
    fireEvent.click(screen.getByRole("button", { name: "Enable Coding Agent" }));
    expect(onToggle).toHaveBeenCalledWith(true);
  });

  it("renders plan approval and diff approval controls", () => {
    const onApprovePlan = vi.fn().mockResolvedValue(undefined);
    const onApproveChange = vi.fn().mockResolvedValue(undefined);
    const task: CodingTaskRecord = {
      task_id: "ctask-1",
      project_id: "proj-1",
      workspace_id: "ws-1",
      workspace_root_id: "root-1",
      repository_id: "repo-1",
      task_type: "fix-bug",
      risk_category: "moderate",
      objective: "Fix pagination bug",
      state: "awaiting-plan-approval",
      baseline: {},
      instructions: ["AGENTS.md"],
      architecture: {},
      change_budget: {},
      retry_count: 0,
      warnings: [],
      limitations: [],
      rollback_note: "Revert via Step 52 snapshot",
      created_at: "2026-12-16T00:00:00Z",
      updated_at: "2026-12-16T00:00:00Z",
    };
    const plan: CodingPlanRecord = {
      plan_id: "cplan-1",
      task_id: "ctask-1",
      current_revision: 1,
      status: "awaiting-plan-approval",
      revision: {
        revision_id: "cprev-1",
        plan_id: "cplan-1",
        task_id: "ctask-1",
        revision_number: 1,
        objective: "Fix pagination bug",
        assumptions: [],
        affected_components: ["repo-1"],
        files_to_read: [],
        files_to_modify: ["src/pagination.py"],
        files_to_create: [],
        files_to_quarantine: [],
        architecture_impact: "",
        data_impact: "",
        security_impact: "",
        ui_impact: "",
        dependency_impact: "",
        tests: ["unit"],
        rollback_plan: "Step 52 snapshot",
        stop_conditions: [],
        cited_instructions: ["AGENTS.md"],
        created_at: "2026-12-16T00:00:00Z",
      },
      created_at: "2026-12-16T00:00:00Z",
      updated_at: "2026-12-16T00:00:00Z",
    };
    const changes: CodingChangeItem[] = [
      {
        change_id: "cchg-1",
        change_set_id: "cset-1",
        task_id: "ctask-1",
        relative_path: "src/pagination.py",
        operation: "modify",
        current_revision: "rev-1",
        proposed_revision: "rev-2",
        diff_text: "- return page\n+ return max(1, page)",
        diff_lines: 2,
        reason: "Clamp page",
        risk_category: "moderate",
        related_tests: [],
        status: "pending_approval",
        created_at: "2026-12-16T00:00:00Z",
      },
    ];

    render(
      <CodingAgentPanel
        enabled={true}
        task={task}
        plan={plan}
        changes={changes}
        onApprovePlan={onApprovePlan}
        onApproveChange={onApproveChange}
      />
    );

    fireEvent.click(screen.getByRole("button", { name: "Plan" }));
    fireEvent.click(screen.getByRole("button", { name: "Approve Plan" }));
    expect(onApprovePlan).toHaveBeenCalledWith("ctask-1");

    fireEvent.click(screen.getByRole("button", { name: "Diffs" }));
    fireEvent.click(screen.getByRole("button", { name: "Approve Change" }));
    expect(onApproveChange).toHaveBeenCalledWith("ctask-1", "cchg-1");
  });
});
