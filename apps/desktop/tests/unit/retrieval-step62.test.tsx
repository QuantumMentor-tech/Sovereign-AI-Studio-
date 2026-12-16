// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { RetrievalPanel } from "../../src/renderer/knowledge/retrieval-panel.js";

describe("RetrievalPanel (Step 62)", () => {
  const mockBridge = {
    getCollectionIndexState: vi.fn(),
    listIndexJobs: vi.fn(),
    listEmbeddingModels: vi.fn(),
    listEmbeddingProfiles: vi.fn(),
    listChunkingProfiles: vi.fn(),
    listBenchmarks: vi.fn(),
    search: vi.fn(),
    indexCollection: vi.fn(),
  };

  beforeEach(() => {
    vi.clearAllMocks();
    mockBridge.getCollectionIndexState.mockResolvedValue({
      ok: true,
      data: {
        knowledge_collection_id: "kcol_1",
        active_generation_id: "igen_1",
        chunking_profile_id: "default-500",
        embedding_profile_id: null,
        chunks_state: "ready",
        keyword_state: "ready",
        vectors_state: "not-indexed",
        hybrid_state: "not-indexed",
        chunk_count: 3,
        vector_dimension: 0,
        stale: false,
        stale_reason: null,
        last_completed_at: "2026-01-01T00:00:00Z",
        updated_at: "2026-01-01T00:00:00Z",
      },
    });
    mockBridge.listIndexJobs.mockResolvedValue({ ok: true, data: { jobs: [], count: 0 } });
    mockBridge.listEmbeddingModels.mockResolvedValue({ ok: true, data: { models: [], count: 0 } });
    mockBridge.listEmbeddingProfiles.mockResolvedValue({ ok: true, data: { profiles: [], count: 0 } });
    mockBridge.listChunkingProfiles.mockResolvedValue({
      ok: true,
      data: {
        profiles: [
          {
            chunking_profile_id: "default-500",
            display_name: "Default Balanced (500 tokens)",
            profile_version: "1.0.0",
            target_tokens: 500,
            maximum_tokens: 750,
            minimum_tokens: 80,
            overlap_tokens: 75,
            status: "active",
          },
        ],
        count: 1,
      },
    });
    mockBridge.listBenchmarks.mockResolvedValue({ ok: true, data: { benchmarks: [], count: 0 } });
    mockBridge.search.mockResolvedValue({
      ok: true,
      data: {
        retrieval_mode: "keyword",
        results: [
          {
            search_result_id: "sres_1",
            retrieval_chunk_id: "chunk_1",
            collection_id: "kcol_1",
            source_id: "src_1",
            source_revision_id: "rev_1",
            source_title: "arch.md",
            source_format: "md",
            chunk_type: "narrative",
            heading_path: "Overview",
            source_locator: { section: "Overview" },
            safe_snippet: "Local SQLite FTS5 search.",
            keyword_score: 1.5,
            vector_score: null,
            hybrid_score: null,
            keyword_rank: 1,
            vector_rank: null,
            final_rank: 1,
            staleness_state: "current",
            explanation: { retrieval_mode: "keyword" },
          },
        ],
        total: 1,
        warnings: ["Vector index unavailable or stale; falling back honestly to keyword search."],
      },
    });

    Object.defineProperty(window, "sovereign", {
      value: { retrieval: mockBridge },
      writable: true,
      configurable: true,
    });
  });

  it("renders local-only search privacy notice and runs search", async () => {
    render(<RetrievalPanel collectionId="kcol_1" />);
    expect(screen.getByText(/Local Knowledge Search & Indexes/i)).toBeTruthy();
    expect(screen.getByText(/no RAG answer generation is performed/i)).toBeTruthy();

    fireEvent.change(screen.getByLabelText("Search Query"), { target: { value: "SQLite" } });
    fireEvent.click(screen.getAllByRole("button", { name: "Search" })[1]);

    await waitFor(() => {
      expect(mockBridge.search).toHaveBeenCalledWith(
        expect.objectContaining({ query: "SQLite", collection_ids: ["kcol_1"] })
      );
      expect(screen.getByText(/arch\.md/)).toBeTruthy();
      expect(screen.getByText(/Local SQLite FTS5 search\./)).toBeTruthy();
    });
  });

  it("displays index state on Indexes tab", async () => {
    render(<RetrievalPanel collectionId="kcol_1" />);
    fireEvent.click(screen.getByRole("button", { name: "Indexes" }));
    await waitFor(() => {
      expect(screen.getByText(/Chunks: ready \(3\)/i)).toBeTruthy();
    });
  });
});
