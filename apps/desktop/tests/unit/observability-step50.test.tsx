// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";

import { ActivityProvider } from "../../src/renderer/activity/activity-context";
import { ActivityView } from "../../src/renderer/activity/activity-view";
import { validateRetentionPolicyRequest } from "../../src/main/observability/observability-validation";

const mockTrace = {
  trace_id: "trace-uuid-1",
  task_request_id: "task_1",
  project_id: "proj_1",
  workspace_id: "ws_1",
  safe_title: "Summarize local architecture",
  intent_category: "summarization",
  route_type: "local-first",
  status: "completed",
  first_event_at: "2026-01-01T00:00:00Z",
  last_event_at: "2026-01-01T00:00:05Z",
  event_count: 1,
  span_count: 1,
  warning_count: 0,
  revision: 1,
  created_at: "2026-01-01T00:00:00Z",
  updated_at: "2026-01-01T00:00:05Z",
};

describe("Step 50 Activity & Observability View", () => {
  beforeEach(() => {
    (window as unknown as { sovereign: unknown }).sovereign = {
      observability: {
        listTaskHistory: vi.fn().mockResolvedValue({ ok: true, data: { items: [mockTrace] } }),
        getTrace: vi.fn().mockResolvedValue({ ok: true, data: { trace: mockTrace } }),
        listEvents: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            events: [
              {
                event_id: "evt-1",
                trace_id: "trace-uuid-1",
                span_id: "span-1",
                parent_span_id: null,
                correlation_id: "corr-1",
                causation_event_id: null,
                event_category: "routing",
                event_type: "route.selected",
                severity: "info",
                entity_kind: "task_request",
                entity_id: "task_1",
                safe_summary: "Selected local-first route.",
                safe_attributes_json: "{}",
                occurred_at: "2026-01-01T00:00:01Z",
                recorded_at: "2026-01-01T00:00:01Z",
                sequence_number: 1,
                schema_version: "1.0",
              },
            ],
          },
        }),
        listSpans: vi.fn().mockResolvedValue({ ok: true, data: { spans: [] } }),
        listDecisions: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            decisions: [
              {
                decision_trace_id: "dec-1",
                trace_id: "trace-uuid-1",
                decision_type: "model-selection",
                decision_entity_id: "sel_1",
                policy_versions_json: "{}",
                decision_result: "local-q4",
                safe_summary: "Selected local model profile.",
                human_action_required: false,
                superseded: false,
                expired: false,
                created_at: "2026-01-01T00:00:02Z",
                factors: [],
              },
            ],
          },
        }),
        listTransitions: vi.fn().mockResolvedValue({ ok: true, data: { transitions: [] } }),
        getPerformanceSummary: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            metrics: {
              step_duration: {
                count: 2,
                minimum: 10,
                maximum: 30,
                mean: 20,
                median: 20,
                standard_deviation: 10,
                unknown_count: 0,
              },
            },
            total_samples: 2,
          },
        }),
        listAuditEvents: vi.fn().mockResolvedValue({ ok: true, data: { audit_events: [] } }),
        getRetentionPolicy: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            retention_policy: {
              policy_id: "default",
              task_history_days: 90,
              security_audit_days: 180,
              performance_metrics_days: 30,
              completed_events_days: 90,
              failed_events_days: 180,
              updated_at: "2026-01-01T00:00:00Z",
            },
          },
        }),
        listDiagnosticExports: vi.fn().mockResolvedValue({ ok: true, data: { exports: [] } }),
        runRetention: vi.fn().mockResolvedValue({ ok: true, data: { retention_run: {} } }),
        exportDiagnostics: vi.fn().mockResolvedValue({ ok: true, data: { export: {}, saved: true, cancelled: false } }),
        updateRetentionPolicy: vi.fn(),
        getTaskHistory: vi.fn(),
      },
    };
  });

  it("renders task history, timeline events, decision traces, and diagnostic warning", async () => {
    render(
      <ActivityProvider>
        <ActivityView />
      </ActivityProvider>
    );

    const traceBtn = await screen.findByText("Summarize local architecture");
    fireEvent.click(traceBtn);

    await waitFor(() => {
      expect(screen.getByText("Selected local-first route.")).toBeTruthy();
    });

    fireEvent.click(screen.getByText("Decision Traces"));
    await waitFor(() => {
      expect(screen.getByText("Selected local model profile.")).toBeTruthy();
    });

    fireEvent.click(screen.getByText("Retention and Diagnostics"));
    await waitFor(() => {
      expect(screen.getByRole("note").textContent).toContain(
        "excludes prompts, responses, credentials, local file paths, and model files"
      );
    });
  });

  it("rejects out-of-range retention policy days", () => {
    expect(() =>
      validateRetentionPolicyRequest({
        task_history_days: 2,
        security_audit_days: 180,
        performance_metrics_days: 30,
        completed_events_days: 90,
        failed_events_days: 180,
      })
    ).toThrow(/between 7 and 365/);
  });
});
