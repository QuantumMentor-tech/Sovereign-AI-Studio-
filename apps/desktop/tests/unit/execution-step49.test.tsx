// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";

import { ExecutionProvider } from "../../src/renderer/execution/execution-context";
import { ExecutionConsole } from "../../src/renderer/execution/execution-console";
import { validateStartExecutionRequest } from "../../src/main/execution/execution-validation";

const mockRun = {
  execution_run_id: "execrun_abc123",
  plan_id: "plan_1",
  plan_revision: 1,
  state: "paused-for-human" as const,
  total_steps: 2,
  completed_steps: 1,
  total_retries: 0,
  max_retries_per_run: 5,
  total_output_bytes: 128,
  current_step_id: "execstep_2",
  error_code: null,
  error_message: null,
  interrupted_reason: "backend_restarted_during_execution",
  outcome_unknown_warning: true,
  created_at: "2026-01-01T00:00:00Z",
  started_at: "2026-01-01T00:00:01Z",
  completed_at: null,
  updated_at: "2026-01-01T00:00:02Z",
};

const mockSteps = [
  {
    execution_step_id: "execstep_1",
    execution_run_id: "execrun_abc123",
    plan_step_id: "step_1",
    step_order: 0,
    execution_kind: "deterministic" as const,
    agent_id: "agent-local",
    skill_id: "skill-summarize",
    selection_decision_id: "sel_1",
    authorization_grant_id: "grant_1",
    state: "completed" as const,
    result_state: "succeeded",
    current_target_kind: "deterministic",
    current_target_id: "deterministic-local",
    attempt_count: 1,
    retry_count: 0,
    fallback_count: 0,
    active_output_id: "out_1",
    error_code: null,
    error_message: null,
    started_at: "2026-01-01T00:00:01Z",
    completed_at: "2026-01-01T00:00:02Z",
    updated_at: "2026-01-01T00:00:02Z",
  },
  {
    execution_step_id: "execstep_2",
    execution_run_id: "execrun_abc123",
    plan_step_id: "step_2",
    step_order: 1,
    execution_kind: "human-checkpoint" as const,
    agent_id: "agent-local",
    skill_id: "skill-summarize",
    selection_decision_id: "sel_2",
    authorization_grant_id: "grant_2",
    state: "waiting-human" as const,
    result_state: null,
    current_target_kind: "human-checkpoint",
    current_target_id: "human",
    attempt_count: 0,
    retry_count: 0,
    fallback_count: 0,
    active_output_id: null,
    error_code: null,
    error_message: null,
    started_at: "2026-01-01T00:00:02Z",
    completed_at: null,
    updated_at: "2026-01-01T00:00:02Z",
  },
];

describe("Step 49 Execution Console", () => {
  beforeEach(() => {
    (window as unknown as { sovereign: unknown }).sovereign = {
      execution: {
        list: vi.fn().mockResolvedValue({ ok: true, data: { executions: [mockRun] } }),
        get: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            execution_run: mockRun,
            steps: mockSteps,
            human_checkpoints: [
              {
                checkpoint_id: "humancp_1",
                execution_run_id: "execrun_abc123",
                execution_step_id: "execstep_2",
                plan_step_id: "step_2",
                status: "pending",
                prompt_summary: "Approve step 2 continuation",
                decision_note: null,
                decided_by: null,
                created_at: "2026-01-01T00:00:02Z",
                decided_at: null,
              },
            ],
          },
        }),
        listSteps: vi.fn().mockResolvedValue({ ok: true, data: { steps: mockSteps, attempts: [] } }),
        listOutputs: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            outputs: [
              {
                output_id: "out_1",
                execution_run_id: "execrun_abc123",
                execution_step_id: "execstep_1",
                plan_step_id: "step_1",
                output_index: 1,
                content_type: "text/plain",
                content_text: "Deterministic step output",
                byte_size: 25,
                content_sha256: "a".repeat(64),
                is_active: true,
                superseded_by_output_id: null,
                rolled_back: false,
                created_at: "2026-01-01T00:00:02Z",
              },
            ],
          },
        }),
        getRecoveryOptions: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            recovery_options: {
              execution_run_id: "execrun_abc123",
              state: "paused-for-human",
              can_resume: true,
              can_rollback: true,
              can_terminate: true,
              outcome_unknown_warning: true,
              interrupted_reason: "backend_restarted_during_execution",
              latest_checkpoint_id: null,
              next_plan_step_id: "step_2",
              pending_step_ids: ["step_2"],
            },
          },
        }),
        approveCheckpoint: vi.fn().mockResolvedValue({
          ok: true,
          data: { execution_run: { ...mockRun, state: "completed" } },
        }),
        cancel: vi.fn().mockResolvedValue({ ok: true, data: { execution_run: { ...mockRun, state: "cancelled" } } }),
        resume: vi.fn().mockResolvedValue({ ok: true, data: { execution_run: mockRun, steps: mockSteps } }),
        terminate: vi.fn().mockResolvedValue({ ok: true, data: { execution_run: mockRun } }),
        rollback: vi.fn().mockResolvedValue({ ok: true, data: { rollback: {}, execution_run: mockRun } }),
        rejectCheckpoint: vi.fn().mockResolvedValue({ ok: true, data: { execution_run: mockRun } }),
        requestRevisionCheckpoint: vi.fn().mockResolvedValue({ ok: true, data: { execution_run: mockRun } }),
        start: vi.fn(),
      },
    };
  });

  it("renders execution runs, inspects run details, outputs, recovery, and approves checkpoint", async () => {
    render(
      <ExecutionProvider>
        <ExecutionConsole />
      </ExecutionProvider>
    );

    const runBtn = await screen.findByText("execrun_abc123");
    fireEvent.click(runBtn);

    await waitFor(() => {
      expect(screen.getByText(/Deterministic step output/)).toBeTruthy();
      expect(screen.getByText(/Approve step 2 continuation/)).toBeTruthy();
      expect(screen.getByRole("alert").textContent).toContain("Outcome unknown");
    });

    fireEvent.click(screen.getByText(/Approve & Continue/));
    await waitFor(() => {
      expect((window as unknown as { sovereign: { execution: { approveCheckpoint: ReturnType<typeof vi.fn> } } }).sovereign.execution.approveCheckpoint).toHaveBeenCalledWith("humancp_1", undefined);
    });
  });

  it("rejects unsupported execution kinds in IPC validation", () => {
    expect(() =>
      validateStartExecutionRequest({
        plan_id: "plan_1",
        step_bindings: [
          {
            plan_step_id: "step_1",
            selection_decision_id: "sel_1",
            authorization_grant_id: "grant_1",
            execution_kind: "shell",
          },
        ],
      })
    ).toThrow(/Unsupported execution_kind/);
  });
});
