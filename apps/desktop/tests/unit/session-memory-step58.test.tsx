// @vitest-environment jsdom
import React from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { SessionMemoryPanel } from "../../src/renderer/sessions/session-memory-panel.js";
import {
  validateMemoryId,
  validateMemoryRevision,
} from "../../src/main/memory/session-memory-validation.js";

afterEach(() => {
  cleanup();
  delete (window as unknown as { sovereign?: unknown }).sovereign;
});

describe("Step 58: Conversation and Session Memory UI & validation", () => {
  it("validates session and memory IDs and revisions strictly", () => {
    expect(validateMemoryId("sess_abc123", "sessionId")).toBe("sess_abc123");
    expect(() => validateMemoryId("../bad", "sessionId")).toThrow();
    expect(validateMemoryRevision(1)).toBe(1);
    expect(() => validateMemoryRevision(0)).toThrow();
  });

  it("renders default history-only notice, candidates, approved items, summaries, conflicts, and context inspector", async () => {
    const approveMock = vi.fn().mockResolvedValue({
      ok: true,
      data: { item: { memory_item_id: "mem_1", status: "approved" } },
    });
    const deleteMock = vi.fn().mockResolvedValue({
      ok: true,
      data: { item: { memory_item_id: "mem_1", status: "deleted" } },
    });

    (window as unknown as { sovereign: unknown }).sovereign = {
      sessionMemory: {
        getSettings: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            settings: {
              session_id: "sess_1",
              project_id: "p1",
              workspace_id: null,
              memory_mode: "history-only",
              compaction_policy: "manual",
              external_extraction: false,
              retention_days: 30,
              archived: false,
              revision: 1,
              updated_at: "2026-12-15T00:00:00Z",
            },
          },
        }),
        listCandidates: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            candidates: [
              {
                candidate_id: "mcand_1",
                project_id: "p1",
                workspace_id: null,
                session_id: "sess_1",
                memory_type: "decision",
                title: "decision: Local only",
                safe_summary: "Use local SQLite",
                source_message_ids: ["m1"],
                confidence: "high",
                verification_state: "user-stated",
                sensitivity_category: "internal",
                status: "candidate",
                revision: 1,
                created_at: "2026-12-15T00:00:00Z",
                updated_at: "2026-12-15T00:00:00Z",
              },
            ],
          },
        }),
        listItems: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            items: [
              {
                memory_item_id: "mem_1",
                project_id: "p1",
                workspace_id: null,
                session_id: "sess_1",
                memory_type: "constraint",
                title: "constraint: Offline",
                safe_summary: "No cloud calls",
                structured_value: {},
                source_message_ids: ["m1"],
                confidence: "high",
                verification_state: "user-verified",
                sensitivity_category: "internal",
                status: "approved",
                revision: 1,
                created_at: "2026-12-15T00:00:00Z",
                updated_at: "2026-12-15T00:00:00Z",
                expires_at: null,
              },
            ],
          },
        }),
        listSummaries: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            summaries: [
              {
                summary_id: "msum_1",
                session_id: "sess_1",
                covered_message_start: 0,
                covered_message_end: 4,
                summary_text: "Discussed local architecture.",
                key_decisions: [],
                key_constraints: [],
                unresolved_questions: [],
                active_action_items: [],
                source_message_ids: [],
                summarizer_kind: "deterministic",
                summary_revision: 1,
                superseded: false,
                created_at: "2026-12-15T00:00:00Z",
              },
            ],
          },
        }),
        listConflicts: vi.fn().mockResolvedValue({
          ok: true,
          data: { conflicts: [] },
        }),
        previewContext: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            session_id: "sess_1",
            system_instruction_tokens: 20,
            task_context_tokens: 10,
            memory_tokens: 15,
            memory_budget_tokens: 700,
            summary_tokens: 12,
            recent_history_tokens: 50,
            current_message_tokens: 8,
            reserved_output_tokens: 512,
            total_estimated_tokens: 115,
            selected_memory_items: [],
            selected_summary_id: "msum_1",
            selected_recent_count: 2,
            excluded_reasons: [],
            truncated: false,
          },
        }),
        approveCandidate: approveMock,
        deleteItem: deleteMock,
      },
    };

    render(<SessionMemoryPanel sessionId="sess_1" />);

    await waitFor(() => {
      expect(screen.getByText(/Structured session memory is off until you enable it/i)).toBeTruthy();
      expect(screen.getByText(/Use local SQLite/)).toBeTruthy();
      expect(screen.getByText(/No cloud calls/)).toBeTruthy();
      expect(screen.getByText(/Discussed local architecture/)).toBeTruthy();
      expect(screen.getByText(/Total Estimated Tokens: 115/)).toBeTruthy();
    });

    fireEvent.click(screen.getByText("Approve"));
    await waitFor(() => {
      expect(approveMock).toHaveBeenCalledWith("sess_1", "mcand_1", { expected_revision: 1 });
    });

    fireEvent.click(screen.getByText("Delete"));
    await waitFor(() => {
      expect(deleteMock).toHaveBeenCalledWith("sess_1", "mem_1", { expected_revision: 1 });
    });

    const text = document.body.textContent ?? "";
    expect(text).not.toMatch(/\b(Global Memory|Cross-Session Search|Train Model)\b/);
  });
});
