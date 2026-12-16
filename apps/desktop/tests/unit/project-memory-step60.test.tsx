// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { ProjectMemoryPanel } from "../../src/renderer/memory/project-memory-panel.js";

describe("ProjectMemoryPanel (Step 60)", () => {
  const mockBridge = {
    getSettings: vi.fn(),
    listItems: vi.fn(),
    createItem: vi.fn(),
    listDecisions: vi.fn(),
    createDecision: vi.fn(),
    listConflicts: vi.fn(),
    listUseRecords: vi.fn(),
    exportProjectMemory: vi.fn(),
  };

  beforeEach(() => {
    vi.clearAllMocks();
    mockBridge.getSettings.mockResolvedValue({
      ok: true,
      data: {
        project_id: "proj_1",
        enabled: true,
        automatic_context_use: true,
        project_budget_ratio: 0.2,
        combined_budget_ratio: 0.3,
        archived: false,
        revision: 1,
        updated_at: "2026-01-01T00:00:00Z",
      },
    });
    mockBridge.listItems.mockResolvedValue({
      ok: true,
      data: {
        items: [
          {
            project_memory_id: "pmem_1",
            project_id: "proj_1",
            scope_type: "project",
            workspace_id: null,
            repository_id: null,
            category: "security-rule",
            title: "Loopback only",
            safe_summary: "Bind 127.0.0.1 only.",
            structured_value: {},
            source_type: "manual",
            source_references: [],
            priority: 5,
            context_eligibility: "automatic",
            verification_state: "user-approved",
            confidence: "high",
            staleness_state: "current",
            status: "active",
            revision: 1,
            created_at: "2026-01-01T00:00:00Z",
            updated_at: "2026-01-01T00:00:00Z",
            expires_at: null,
            last_used_at: null,
          },
        ],
        count: 1,
      },
    });
    mockBridge.listDecisions.mockResolvedValue({ ok: true, data: { decisions: [], count: 0 } });
    mockBridge.listConflicts.mockResolvedValue({ ok: true, data: { conflicts: [], count: 0 } });
    mockBridge.listUseRecords.mockResolvedValue({ ok: true, data: { records: [], count: 0 } });
    mockBridge.createItem.mockResolvedValue({ ok: true, data: {} });
    mockBridge.createDecision.mockResolvedValue({ ok: true, data: {} });
    mockBridge.exportProjectMemory.mockResolvedValue({ ok: true, data: { record: {}, content: '{"items":[]}' } });

    Object.defineProperty(window, "sovereign", {
      value: { projectMemory: mockBridge },
      writable: true,
      configurable: true,
    });
  });

  it("renders project-scoped overview and tabs", async () => {
    render(<ProjectMemoryPanel projectId="proj_1" />);
    expect(screen.getByText(/Project & Workspace Memory \(proj_1\)/i)).toBeTruthy();
    await waitFor(() => {
      expect(screen.getByText(/Active items: 1/i)).toBeTruthy();
    });
  });

  it("creates a project memory item on the Memory tab", async () => {
    render(<ProjectMemoryPanel projectId="proj_1" />);
    fireEvent.click(screen.getByRole("button", { name: "Memory" }));
    fireEvent.change(screen.getByLabelText("Title"), { target: { value: "Offline goal" } });
    fireEvent.change(screen.getByLabelText("Summary"), { target: { value: "No external calls." } });
    fireEvent.click(screen.getByRole("button", { name: /Save Project Memory/i }));

    await waitFor(() => {
      expect(mockBridge.createItem).toHaveBeenCalledWith(
        "proj_1",
        expect.objectContaining({ title: "Offline goal", safe_summary: "No external calls." })
      );
    });
  });

  it("records an architecture decision on the Architecture Decisions tab", async () => {
    render(<ProjectMemoryPanel projectId="proj_1" />);
    fireEvent.click(screen.getByRole("button", { name: "Architecture Decisions" }));
    fireEvent.change(screen.getByLabelText("Decision Title"), { target: { value: "SQLite Storage" } });
    fireEvent.change(screen.getByLabelText("Decision Context"), { target: { value: "Local persistence" } });
    fireEvent.change(screen.getByLabelText("Decision Statement"), { target: { value: "Use SQLite WAL mode" } });
    fireEvent.click(screen.getByRole("button", { name: /Record Accepted Decision/i }));

    await waitFor(() => {
      expect(mockBridge.createDecision).toHaveBeenCalledWith(
        "proj_1",
        expect.objectContaining({ title: "SQLite Storage", status: "accepted" })
      );
    });
  });
});
