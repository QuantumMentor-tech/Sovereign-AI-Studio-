// @vitest-environment jsdom
import React from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { BrowserResearchPanel } from "../../src/renderer/tools/browser-research-panel.js";
import {
  validateBrowserId,
  validateBrowserRevision,
  validateInspectUrlInput,
} from "../../src/main/browser/browser-validation.js";

afterEach(() => {
  cleanup();
  delete (window as unknown as { sovereign?: unknown }).sovereign;
});

describe("Step 55: Browser and Research Tools validation & UI", () => {
  it("validates browser IDs, revisions, and URLs strictly", () => {
    expect(validateBrowserId("srcset_abc123", "sourceSetId")).toBe("srcset_abc123");
    expect(() => validateBrowserId("../bad", "sourceSetId")).toThrow();
    expect(validateBrowserRevision(1)).toBe(1);
    expect(() => validateBrowserRevision(0)).toThrow();
    expect(validateInspectUrlInput(" https://example.com ")).toBe("https://example.com");
    expect(() => validateInspectUrlInput("")).toThrow();
  });

  it("renders URL review, sessions, source sets, evidence table, citations, and comparison without unsafe controls", async () => {
    const inspectMock = vi.fn().mockResolvedValue({
      ok: true,
      data: {
        valid: true,
        normalized_url: "https://example.com/docs",
        display_url: "https://example.com/docs",
        hostname: "example.com",
        scheme: "https",
        port: 443,
        http_warning: false,
        blocked_reason: null,
        policy_version: "1.0.0",
        cookie_policy: "no-persistent-cookies",
        download_policy: "blocked",
        javascript_policy: "disabled-in-static-fetch",
        max_redirects: 5,
      },
    });
    const cancelMock = vi.fn().mockResolvedValue({ ok: true, data: { session: { state: "cancelled" } } });

    (window as unknown as { sovereign: unknown }).sovereign = {
      browser: {
        inspectUrl: inspectMock,
        listSessions: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            sessions: [
              {
                browser_session_id: "bsess_1",
                mode: "static-fetch",
                trace_id: null,
                execution_run_id: null,
                authorization_grant_id: "grant_1",
                state: "active",
                request_count: 1,
                origin_count: 1,
                max_pages: 20,
                max_origins: 10,
                started_at: "2026-12-01T00:00:00Z",
                updated_at: "2026-12-01T00:00:00Z",
                completed_at: null,
                revision: 1,
              },
            ],
          },
        }),
        cancelSession: cancelMock,
      },
      research: {
        listSourceSets: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            source_sets: [
              {
                source_set_id: "srcset_1",
                project_id: "proj_1",
                workspace_id: null,
                task_request_id: null,
                plan_id: null,
                title: "Safety Research",
                description: "Public docs",
                status: "active",
                source_count: 1,
                revision: 1,
                created_at: "2026-12-01T00:00:00Z",
                updated_at: "2026-12-01T00:00:00Z",
              },
            ],
          },
        }),
        listSources: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            sources: [
              {
                source_id: "rsrc_1",
                source_set_id: "srcset_1",
                normalized_url: "https://example.com/docs",
                display_url: "https://example.com/docs",
                hostname: "example.com",
                title: "Example Docs",
                description: "Desc",
                author: "unknown",
                published_at: null,
                modified_at: null,
                retrieved_at: "2026-12-01T00:00:00Z",
                content_type: "text/html",
                content_digest: "abc",
                extraction_confidence: "high",
                freshness_state: "unknown",
                robots_state: "allowed",
                citation_state: "cited",
                revision: 1,
              },
            ],
          },
        }),
        listEvidence: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            evidence: [
              {
                evidence_id: "reved_1",
                source_id: "rsrc_1",
                claim_id: "c1",
                excerpt: "Public excerpt",
                excerpt_start_hint: null,
                safe_summary: "Summary",
                relevance: "high",
                support_type: "supports",
                confidence: "high",
                created_at: "2026-12-01T00:00:00Z",
              },
            ],
          },
        }),
        listCitations: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            citations: [
              {
                citation_id: "rcit_1",
                source_id: "rsrc_1",
                citation_style: "markdown",
                author_display: "unknown",
                title: "Example Docs",
                publisher: "example.com",
                published_at: null,
                retrieved_at: "2026-12-01T00:00:00Z",
                display_url: "https://example.com/docs",
                locator: "",
                created_at: "2026-12-01T00:00:00Z",
                formatted_text: "- **Example Docs** — unknown",
              },
            ],
          },
        }),
        getComparison: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            comparison: {
              comparison_id: "rcmp_1",
              source_set_id: "srcset_1",
              topic: "Safety",
              source_ids: ["rsrc_1"],
              agreements: ["c1"],
              disagreements: [],
              date_differences: [],
              scope_differences: [],
              evidence_gaps: [],
              confidence: "medium",
              created_at: "2026-12-01T00:00:00Z",
            },
          },
        }),
      },
    };

    render(<BrowserResearchPanel />);

    await waitFor(() => {
      expect(screen.getByText("Safety Research")).toBeTruthy();
      expect(screen.getByText("bsess_1")).toBeTruthy();
    });

    fireEvent.change(screen.getByLabelText("Inspect Public URL"), {
      target: { value: "https://example.com/docs" },
    });
    fireEvent.click(screen.getByText("Inspect URL"));
    await waitFor(() => {
      expect(inspectMock).toHaveBeenCalledWith("https://example.com/docs");
      expect(screen.getByText(/no-persistent-cookies/)).toBeTruthy();
    });

    fireEvent.click(screen.getByText("Cancel Session"));
    await waitFor(() => {
      expect(cancelMock).toHaveBeenCalledWith("bsess_1");
    });

    fireEvent.click(screen.getByText("Safety Research"));
    await waitFor(() => {
      expect(screen.getByText("Example Docs")).toBeTruthy();
    });

    fireEvent.click(screen.getByText("Example Docs"));
    await waitFor(() => {
      expect(screen.getByText("Public excerpt")).toBeTruthy();
      expect(screen.getByText("supports")).toBeTruthy();
    });

    const text = document.body.textContent ?? "";
    expect(text).not.toMatch(/\b(Set Cookies|Custom Headers|Run JavaScript|Download File|Submit Form)\b/);
  });
});
