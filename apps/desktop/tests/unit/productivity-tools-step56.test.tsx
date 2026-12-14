// @vitest-environment jsdom
import React from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { ProductivityToolsPanel } from "../../src/renderer/tools/productivity-tools-panel.js";
import {
  validateProductivityId,
  validateProductivityRevision,
  validateRelativePathInput,
} from "../../src/main/productivity/productivity-validation.js";

afterEach(() => {
  cleanup();
  delete (window as unknown as { sovereign?: unknown }).sovereign;
});

describe("Step 56: Productivity Tools validation & UI", () => {
  it("validates productivity IDs, revisions, and workspace-relative paths strictly", () => {
    expect(validateProductivityId("pdoc_abc123", "documentId")).toBe("pdoc_abc123");
    expect(() => validateProductivityId("../bad", "documentId")).toThrow();
    expect(validateProductivityRevision(1)).toBe(1);
    expect(() => validateProductivityRevision(0)).toThrow();
    expect(validateRelativePathInput("docs/report.md")).toBe("docs/report.md");
    expect(() => validateRelativePathInput("../secret.txt")).toThrow();
    expect(() => validateRelativePathInput("C:\\secret.txt")).toThrow();
  });

  it("renders formats, documents, spreadsheets, email drafts, profiles, and transformations without send/macro/formula-eval controls", async () => {
    const approveMock = vi.fn().mockResolvedValue({
      ok: true,
      data: { transformation: { transformation_id: "ptrn_1", state: "approved" } },
    });

    (window as unknown as { sovereign: unknown }).sovereign = {
      productivity: {
        listFormats: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            formats: [
              {
                format_id: "md",
                category: "document",
                capability_state: "available",
                parser_name: "stdlib-markdown",
                supports_read: true,
                supports_write_proposal: true,
                policy_version: "1.0.0",
              },
            ],
          },
        }),
        listDocuments: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            documents: [
              {
                document_id: "pdoc_1",
                workspace_root_id: "ws_1",
                safe_filename: "notes.md",
                declared_format: "md",
                detected_format: "md",
                capability_state: "available",
                title: "Notes",
                author: "unknown",
                page_count: 1,
                section_count: 1,
                paragraph_count: 2,
                table_count: 0,
                link_count: 0,
                extraction_confidence: "high",
                content_digest: "abc",
                warnings: [],
                preview: {},
                created_at: "2026-12-01T00:00:00Z",
                updated_at: "2026-12-01T00:00:00Z",
              },
            ],
          },
        }),
        listSpreadsheets: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            spreadsheets: [
              {
                workbook_id: "psht_1",
                workspace_root_id: "ws_1",
                safe_filename: "budget.xlsx",
                format: "xlsx",
                worksheet_count: 1,
                formula_count: 3,
                external_link_count: 0,
                macro_state: "none",
                calculation_state: "never-evaluated",
                content_digest: "def",
                warnings: [],
                worksheets: [],
                created_at: "2026-12-01T00:00:00Z",
                updated_at: "2026-12-01T00:00:00Z",
              },
            ],
          },
        }),
        listEmailMessages: vi.fn().mockResolvedValue({ ok: true, data: { messages: [] } }),
        listEmailDrafts: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            drafts: [
              {
                draft_id: "edraft_1",
                in_reply_to: null,
                references: [],
                to: ["bob@example.com"],
                cc: [],
                bcc: [],
                subject: "Local Draft Subject",
                plain_text_body: "Body",
                html_body: null,
                attachment_references: [],
                security_warnings: [],
                status: "draft",
                revision: 1,
                created_at: "2026-12-01T00:00:00Z",
                updated_at: "2026-12-01T00:00:00Z",
              },
            ],
          },
        }),
        listDataProfiles: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            profiles: [
              {
                profile_id: "pdat_1",
                workspace_root_id: "ws_1",
                safe_filename: "users.json",
                format: "json",
                record_count: 10,
                field_count: 3,
                schema: [],
                null_counts: {},
                duplicate_count: 0,
                validation_warnings: [],
                content_digest: "ghi",
                profile_revision: 1,
                created_at: "2026-12-01T00:00:00Z",
              },
            ],
          },
        }),
        listTransformations: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            transformations: [
              {
                transformation_id: "ptrn_1",
                workspace_root_id: "ws_1",
                target_relative_path: "out.csv",
                category: "spreadsheet",
                target_format: "csv",
                operations: [],
                safe_preview: {},
                content_digest: "jkl",
                estimated_output_size: 120,
                warnings: [],
                state: "awaiting-approval",
                workspace_proposal_id: null,
                expires_at: "2026-12-01T01:00:00Z",
                revision: 1,
                created_at: "2026-12-01T00:00:00Z",
                updated_at: "2026-12-01T00:00:00Z",
              },
            ],
          },
        }),
        approveTransformation: approveMock,
        rejectTransformation: vi.fn(),
      },
    };

    render(<ProductivityToolsPanel />);

    await waitFor(() => {
      expect(screen.getByText(/notes.md/)).toBeTruthy();
      expect(screen.getByText(/budget.xlsx/)).toBeTruthy();
      expect(screen.getByText(/never-evaluated/)).toBeTruthy();
      expect(screen.getByText(/Local Draft Subject/)).toBeTruthy();
      expect(screen.getByText(/users.json/)).toBeTruthy();
      expect(screen.getByText(/Does not send email/i)).toBeTruthy();
    });

    fireEvent.click(screen.getByText("Approve"));
    await waitFor(() => {
      expect(approveMock).toHaveBeenCalledWith("ptrn_1", { expected_revision: 1 });
    });

    const text = document.body.textContent ?? "";
    expect(text).not.toMatch(/\b(Send Email|Execute Macro|Evaluate Formula)\b/);
  });
});
