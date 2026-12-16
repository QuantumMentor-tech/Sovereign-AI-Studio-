// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { KnowledgePanel } from "../../src/renderer/knowledge/knowledge-panel.js";

describe("KnowledgePanel (Step 61)", () => {
  const mockBridge = {
    listCollections: vi.fn(),
    createCollection: vi.fn(),
    listSources: vi.fn(),
    registerSource: vi.fn(),
    selectLocalSource: vi.fn(),
    listIngestionJobs: vi.fn(),
    listRevisions: vi.fn(),
    listSections: vi.fn(),
    listTables: vi.fn(),
    exportCollection: vi.fn(),
  };

  beforeEach(() => {
    vi.clearAllMocks();
    mockBridge.listCollections.mockResolvedValue({
      ok: true,
      data: {
        collections: [
          {
            knowledge_collection_id: "kcol_1",
            project_id: "proj_default",
            workspace_id: null,
            name: "Design Docs",
            description: "",
            scope: "project",
            status: "active",
            source_count: 1,
            document_count: 1,
            section_count: 2,
            table_count: 0,
            total_normalized_characters: 120,
            revision: 1,
            created_at: "2026-01-01T00:00:00Z",
            updated_at: "2026-01-01T00:00:00Z",
            archived_at: null,
          },
        ],
        count: 1,
      },
    });
    mockBridge.listSources.mockResolvedValue({ ok: true, data: { sources: [], count: 0 } });
    mockBridge.listIngestionJobs.mockResolvedValue({ ok: true, data: { jobs: [], count: 0 } });
    mockBridge.createCollection.mockResolvedValue({
      ok: true,
      data: { knowledge_collection_id: "kcol_2", name: "Specs" },
    });
    mockBridge.registerSource.mockResolvedValue({
      ok: true,
      data: { source: { safe_name: "notes.md", duplicate_state: "unique" }, validation: {} },
    });

    Object.defineProperty(window, "sovereign", {
      value: { knowledge: mockBridge },
      writable: true,
      configurable: true,
    });
  });

  it("renders local-only privacy notice and collections", async () => {
    render(<KnowledgePanel />);
    expect(screen.getByText(/Local Knowledge Collections & Ingestion/i)).toBeTruthy();
    expect(screen.getByText(/Private filesystem paths remain hidden/i)).toBeTruthy();
    await waitFor(() => {
      expect(screen.getByText("Design Docs")).toBeTruthy();
    });
  });

  it("creates a new collection", async () => {
    render(<KnowledgePanel />);
    fireEvent.change(screen.getByLabelText("Collection Name"), { target: { value: "Specs" } });
    fireEvent.click(screen.getByRole("button", { name: /Create Collection/i }));
    await waitFor(() => {
      expect(mockBridge.createCollection).toHaveBeenCalledWith(
        expect.objectContaining({ name: "Specs", scope: "project" })
      );
    });
  });

  it("registers a manual source on the Sources tab", async () => {
    render(<KnowledgePanel />);
    await waitFor(() => expect(screen.getByText("Design Docs")).toBeTruthy());
    fireEvent.click(screen.getByRole("button", { name: "Sources" }));
    fireEvent.change(screen.getByLabelText("Manual Content"), { target: { value: "# Hello\nWorld" } });
    fireEvent.click(screen.getByRole("button", { name: /Register Source/i }));
    await waitFor(() => {
      expect(mockBridge.registerSource).toHaveBeenCalledWith(
        "kcol_1",
        expect.objectContaining({ source_type: "manual-text", manual_text: "# Hello\nWorld" })
      );
    });
  });
});
