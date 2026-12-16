// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { LongTermMemoryPanel } from "../../src/renderer/memory/long-term-memory-panel.js";

describe("LongTermMemoryPanel (Step 59)", () => {
  const mockBridge = {
    getSettings: vi.fn(),
    updateSettings: vi.fn(),
    listItems: vi.fn(),
    createItem: vi.fn(),
    archiveItem: vi.fn(),
    deleteItem: vi.fn(),
    listConflicts: vi.fn(),
    resolveConflict: vi.fn(),
    listUseRecords: vi.fn(),
    exportMemories: vi.fn(),
  };

  beforeEach(() => {
    vi.clearAllMocks();
    mockBridge.getSettings.mockResolvedValue({
      ok: true,
      data: {
        user_profile_id: "default",
        enabled: true,
        automatic_context_use: false,
        suggestion_enabled: true,
        default_budget_ratio: 0.15,
        max_budget_ratio: 0.25,
        default_expiration: "never",
        revision: 1,
        updated_at: "2026-01-01T00:00:00Z",
      },
    });
    mockBridge.listItems.mockResolvedValue({
      ok: true,
      data: {
        items: [
          {
            long_term_memory_id: "ltm_1",
            user_profile_id: "default",
            category: "communication-preference",
            scope: "global",
            scope_target: null,
            title: "Concise replies",
            statement: "Keep answers concise and structured.",
            structured_value: {},
            source_type: "manual",
            confidence: "high",
            verification_state: "user-approved",
            sensitivity_category: "internal",
            context_eligibility: "automatic",
            priority: 4,
            status: "active",
            revision: 1,
            expiration_policy: "never",
            created_at: "2026-01-01T00:00:00Z",
            updated_at: "2026-01-01T00:00:00Z",
            last_used_at: null,
            expires_at: null,
          },
        ],
        count: 1,
      },
    });
    mockBridge.listConflicts.mockResolvedValue({ ok: true, data: { conflicts: [], count: 0 } });
    mockBridge.listUseRecords.mockResolvedValue({ ok: true, data: { records: [], count: 0 } });
    mockBridge.createItem.mockResolvedValue({ ok: true, data: {} });
    mockBridge.exportMemories.mockResolvedValue({
      ok: true,
      data: { record: {}, content: '{"items":[]}' },
    });

    Object.defineProperty(window, "sovereign", {
      value: { longTermMemory: mockBridge },
      writable: true,
      configurable: true,
    });
  });

  it("renders local-only privacy notice and existing memories", async () => {
    render(<LongTermMemoryPanel />);
    expect(screen.getByText(/Long-Term Memory & User Profile/i)).toBeTruthy();
    expect(screen.getByText(/never uploaded or used to train models/i)).toBeTruthy();
    await waitFor(() => {
      expect(screen.getByText(/Concise replies/i)).toBeTruthy();
    });
  });

  it("creates a new long-term memory through the typed bridge", async () => {
    render(<LongTermMemoryPanel />);
    await waitFor(() => expect(mockBridge.listItems).toHaveBeenCalled());

    fireEvent.change(screen.getByLabelText("Title"), { target: { value: "Output format" } });
    fireEvent.change(screen.getByLabelText("Statement"), {
      target: { value: "Use Markdown tables for comparisons." },
    });
    fireEvent.click(screen.getByRole("button", { name: /Save Long-Term Memory/i }));

    await waitFor(() => {
      expect(mockBridge.createItem).toHaveBeenCalledWith(
        expect.objectContaining({
          title: "Output format",
          statement: "Use Markdown tables for comparisons.",
        })
      );
    });
  });

  it("exports sanitized JSON", async () => {
    render(<LongTermMemoryPanel />);
    await waitFor(() => expect(mockBridge.listItems).toHaveBeenCalled());
    fireEvent.click(screen.getByRole("button", { name: /Export JSON/i }));
    await waitFor(() => {
      expect(mockBridge.exportMemories).toHaveBeenCalledWith("default", "json");
      expect(screen.getByText(/\{"items":\[\]\}/)).toBeTruthy();
    });
  });
});
