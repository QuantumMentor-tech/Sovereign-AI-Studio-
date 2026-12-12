// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";

import { WorkspaceAccessPanel } from "../../src/renderer/tools/workspace-access-panel";
import { WorkspaceRootTokenStore } from "../../src/main/workspaces/workspace-root-token-store";

const mockRoot = {
  workspace_root_id: "wsroot_1",
  project_id: "default-project",
  workspace_id: "ws_1",
  safe_name: "sample_project",
  platform: "win32",
  availability_state: "active" as const,
  policy_version: "1.0.0",
  revision: 1,
  created_at: "2026-01-01T00:00:00Z",
  updated_at: "2026-01-01T00:00:00Z",
  last_validated_at: "2026-01-01T00:00:00Z",
};

const mockProposal = {
  change_proposal_id: "wsprop_1",
  workspace_root_id: "wsroot_1",
  operation_kind: "replace-text",
  state: "awaiting-approval",
  safe_summary: "Replace text in src/app.py (1 changed lines)",
  risk_level: "high",
  required_permissions_json: '["workspace.file.write"]',
  expected_revisions_json: "{}",
  preview_json: "{}",
  expires_at: "2026-01-01T01:00:00Z",
  revision: 1,
  created_at: "2026-01-01T00:00:00Z",
  updated_at: "2026-01-01T00:00:00Z",
  items: [
    {
      item_id: "wsitem_1",
      change_proposal_id: "wsprop_1",
      relative_path: "src/app.py",
      destination_relative_path: null,
      item_action: "replace-text",
      old_digest: "abc",
      new_digest: "def",
      unified_diff: "--- a/src/app.py\n+++ b/src/app.py\n@@ -1 +1 @@\n-old\n+new\n",
      changed_line_count: 1,
    },
  ],
};

describe("Step 52 Workspace Tools UI and Token Store", () => {
  beforeEach(() => {
    (window as unknown as { sovereign: unknown }).sovereign = {
      workspaceTools: {
        listRoots: vi.fn().mockResolvedValue({ ok: true, data: { workspace_roots: [mockRoot] } }),
        listProposals: vi.fn().mockResolvedValue({ ok: true, data: { proposals: [mockProposal] } }),
        getProposal: vi.fn().mockResolvedValue({ ok: true, data: { proposal: mockProposal } }),
        approveProposal: vi.fn().mockResolvedValue({
          ok: true,
          data: { proposal: { ...mockProposal, state: "approved" } },
        }),
        rejectProposal: vi.fn().mockResolvedValue({ ok: true, data: { proposal: mockProposal } }),
        listOperations: vi.fn().mockResolvedValue({ ok: true, data: { operations: [] } }),
        listQuarantine: vi.fn().mockResolvedValue({ ok: true, data: { quarantine_items: [] } }),
        selectRoot: vi.fn().mockResolvedValue({
          ok: true,
          data: { selection_token: "tok-1", safe_name: "sample_project", expires_at: "2026-01-01T00:05:00Z" },
        }),
        registerRoot: vi.fn().mockResolvedValue({ ok: true, data: { workspace_root: mockRoot } }),
        validateRoot: vi.fn().mockResolvedValue({ ok: true, data: { workspace_root: mockRoot } }),
        revokeRoot: vi.fn().mockResolvedValue({ ok: true, data: { workspace_root: mockRoot } }),
      },
    };
  });

  it("renders workspace root without absolute path, opens diff review, approves proposal, and has no permanent delete", async () => {
    render(<WorkspaceAccessPanel />);

    expect(await screen.findByText("sample_project")).toBeTruthy();
    expect(screen.queryByText(/C:\\/)).toBeNull();
    expect(screen.queryByText(/Delete Permanently/i)).toBeNull();

    const propBtn = await screen.findByText(/Replace text in src\/app\.py/);
    fireEvent.click(propBtn);

    await waitFor(() => {
      expect(screen.getByText(/Diff Review:/)).toBeTruthy();
      expect(screen.getByText(/\+new/)).toBeTruthy();
    });

    fireEvent.click(screen.getByText("Approve"));
    await waitFor(() => {
      expect((window as unknown as { sovereign: { workspaceTools: { approveProposal: ReturnType<typeof vi.fn> } } }).sovereign.workspaceTools.approveProposal).toHaveBeenCalledWith("wsprop_1", 1);
    });
  });

  it("enforces single-use selection tokens in WorkspaceRootTokenStore", () => {
    const store = new WorkspaceRootTokenStore();
    const issued = store.issue("E:\\Projects\\demo", "demo");
    const consumed = store.consume(issued.selection_token);
    expect(consumed.safeName).toBe("demo");
    expect(() => store.consume(issued.selection_token)).toThrow(/Invalid or already used/);
  });
});
