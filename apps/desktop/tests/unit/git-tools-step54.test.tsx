// @vitest-environment jsdom
import React from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { GitToolsPanel } from "../../src/renderer/tools/git-tools-panel.js";
import { validateGitId, validateGitRevision } from "../../src/main/git/git-validation.js";

afterEach(() => {
  cleanup();
  delete (window as unknown as { sovereign?: unknown }).sovereign;
});

describe("Step 54: Git and Repository Management validation & UI", () => {
  it("validates git IDs and revisions strictly", () => {
    expect(validateGitId("gitrepo_abc123", "repositoryId")).toBe("gitrepo_abc123");
    expect(() => validateGitId("../bad", "repositoryId")).toThrow();
    expect(validateGitRevision(1)).toBe(1);
    expect(() => validateGitRevision(0)).toThrow();
  });

  it("renders local repositories, status, branches, history, and proposals without remote controls", async () => {
    const approveMock = vi.fn().mockResolvedValue({
      ok: true,
      data: { proposal: { proposal_id: "gitprop_1", state: "approved" } },
    });

    (window as unknown as { sovereign: unknown }).sovereign = {
      git: {
        listRepositories: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            repositories: [
              {
                repository_id: "gitrepo_1",
                workspace_root_id: "wsroot_1",
                project_id: "p1",
                workspace_id: "w1",
                safe_name: "proj",
                relative_repository_root: "",
                repository_state: "active",
                current_branch: "main",
                head_commit: "1234567890abcdef",
                git_version: "2.47.0",
                policy_version: "1.0.0",
                revision: 1,
                created_at: "2026-01-01T00:00:00Z",
                updated_at: "2026-01-01T00:00:00Z",
              },
            ],
          },
        }),
        listProposals: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            proposals: [
              {
                proposal_id: "gitprop_1",
                repository_id: "gitrepo_1",
                operation_kind: "commit",
                state: "awaiting-approval",
                safe_summary: "Commit staged changes",
                expected_head: "1234567890abcdef",
                expected_branch: "main",
                expected_repo_revision: 1,
                payload_json: "{}",
                preview_json: "{}",
                revision: 1,
                expires_at: "2026-01-01T00:10:00Z",
                created_at: "2026-01-01T00:00:00Z",
                updated_at: "2026-01-01T00:00:00Z",
              },
            ],
          },
        }),
        getStatus: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            entries: [
              {
                relative_path: ".env",
                index_state: "?",
                worktree_state: "?",
                staged: false,
                unstaged: false,
                untracked: true,
                conflicted: false,
                protected: true,
              },
            ],
          },
        }),
        listBranches: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            branches: [{ name: "main", is_current: true, commit_hash: "1234567890abcdef" }],
          },
        }),
        listHistory: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            commits: [
              {
                commit_hash: "1234567890abcdef",
                short_hash: "12345678",
                subject: "Initial commit",
                author_name: "Tester",
                author_email_redacted: "example.invalid",
                authored_at: "2026-01-01T00:00:00Z",
              },
            ],
          },
        }),
        approveProposal: approveMock,
        rejectProposal: vi.fn(),
      },
    };

    render(<GitToolsPanel />);

    await waitFor(() => {
      expect(screen.getByText("proj")).toBeTruthy();
    });

    fireEvent.click(screen.getByText("proj"));
    await waitFor(() => {
      expect(screen.getByText(/Protected — content hidden/)).toBeTruthy();
      expect(screen.getByText(/Initial commit/)).toBeTruthy();
    });

    fireEvent.click(screen.getByText("Approve"));
    await waitFor(() => {
      expect(approveMock).toHaveBeenCalledWith("gitprop_1", 1);
    });

    const text = document.body.textContent ?? "";
    expect(text).not.toMatch(/\b(Push|Pull|Clone|Force Push|Reset Hard)\b/);
  });
});
