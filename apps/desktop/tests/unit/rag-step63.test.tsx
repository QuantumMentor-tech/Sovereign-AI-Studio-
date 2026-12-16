// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { RagPanel } from "../../src/renderer/rag/rag-panel.js";

describe("RagPanel (Step 63)", () => {
  const mockBridge = {
    previewContext: vi.fn(),
    createRun: vi.fn(),
    getEvidence: vi.fn(),
    getContext: vi.fn(),
    getClaims: vi.fn(),
    getCitations: vi.fn(),
    getValidation: vi.fn(),
    approveExternalTransfer: vi.fn(),
    rejectExternalTransfer: vi.fn(),
  };

  beforeEach(() => {
    vi.clearAllMocks();
    mockBridge.previewContext.mockResolvedValue({
      ok: true,
      data: {
        context_blocks: [
          {
            context_block_id: "cblk_1",
            rag_run_id: "rag_prev",
            block_type: "retrieved-evidence",
            source_reference: "S1:src_1@rev_1",
            trust_level: "untrusted-retrieved",
            token_estimate: 25,
            priority: 3,
            inclusion_reason: "rank-1",
            content_digest: "abc",
            position: 1,
          },
        ],
        evidence_blocks: [],
      },
    });
    mockBridge.createRun.mockResolvedValue({
      ok: true,
      data: {
        run: { rag_run_id: "rag_1", state: "completed" },
        answer: { answer: "[S1] Sovereign runs locally." },
      },
    });
    mockBridge.getEvidence.mockResolvedValue({ ok: true, data: { evidence: [], count: 0 } });
    mockBridge.getContext.mockResolvedValue({ ok: true, data: { context_blocks: [], count: 0 } });
    mockBridge.getClaims.mockResolvedValue({ ok: true, data: { claims: [], count: 0 } });
    mockBridge.getCitations.mockResolvedValue({
      ok: true,
      data: {
        citations: [
          {
            citation_id: "cit_1",
            rag_run_id: "rag_1",
            citation_label: "S1",
            source_id: "src_1",
            source_revision_id: "rev_1",
            retrieval_chunk_id: "chk_1",
            source_title: "arch.md",
            source_locator: {},
            evidence_block_id: "ev_1",
            excerpt_digest: "abc",
            freshness_state: "current",
            created_at: "2026-01-01T00:00:00Z",
          },
        ],
        count: 1,
      },
    });
    mockBridge.getValidation.mockResolvedValue({
      ok: true,
      data: {
        validation_id: "rval_1",
        rag_run_id: "rag_1",
        valid: true,
        citation_count: 1,
        unsupported_claim_count: 0,
        contradiction_count: 0,
        warnings: [],
        errors: [],
        validated_at: "2026-01-01T00:00:00Z",
      },
    });

    Object.defineProperty(window, "sovereign", {
      value: { rag: mockBridge },
      writable: true,
      configurable: true,
    });
  });

  it("previews context with untrusted-retrieved trust level", async () => {
    render(<RagPanel collectionIds={["kcol_1"]} />);
    fireEvent.change(screen.getByLabelText("RAG Query"), { target: { value: "How does it run?" } });
    fireEvent.click(screen.getByRole("button", { name: "Context Preview" }));
    await waitFor(() => {
      expect(screen.getByText(/untrusted-retrieved/)).toBeTruthy();
    });
  });

  it("generates grounded answer and displays validated citations", async () => {
    render(<RagPanel collectionIds={["kcol_1"]} />);
    fireEvent.change(screen.getByLabelText("RAG Query"), { target: { value: "How does it run?" } });
    fireEvent.click(screen.getByRole("button", { name: "Generate" }));
    await waitFor(() => {
      expect(screen.getByText(/\[S1\] Sovereign runs locally\./)).toBeTruthy();
      expect(screen.getByText(/\[S1\] arch\.md/)).toBeTruthy();
      expect(screen.getByText(/Validation: Valid/)).toBeTruthy();
    });
  });
});
