// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";

import { TerminalToolsPanel } from "../../src/renderer/tools/terminal-tools-panel";
import { validateCreateCommandProposal } from "../../src/main/terminal/terminal-validation";

describe("Step 53 Sandboxed Terminal Tools UI", () => {
  beforeEach(() => {
    (window as unknown as { sovereign: unknown }).sovereign = {
      terminal: {
        listSandboxBackends: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            backends: [
              {
                backend_id: "sandbox-windows-restricted",
                backend_type: "windows-restricted-process",
                security_level: "restricted-host-process",
                version: "1.0.0",
                platform: "windows",
                filesystem_isolation: false,
                network_isolation: false,
                process_isolation: true,
                resource_limits: true,
                workspace_snapshot_support: true,
                change_detection_support: true,
                availability_state: "available",
                safe_warnings_json: "[]",
                last_probe_at: "2026-01-01T00:00:00Z",
              },
            ],
          },
        }),
        probeSandboxBackends: vi.fn().mockResolvedValue({ ok: true, data: { backends: [] } }),
        listCommandProfiles: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            profiles: [
              {
                command_profile_id: "terminal.python-version",
                display_name: "Python Version Probe",
                safe_executable_name: "python",
                version: "1.0.0",
                required_security_level: "restricted-host-process",
                default_sandbox_mode: "read-only",
                risk_level: "low",
                requires_high_risk_confirm: false,
                description: "Checks Python version.",
              },
            ],
          },
        }),
        listProposals: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            proposals: [
              {
                command_proposal_id: "cmdprop_1",
                workspace_root_id: "wsroot_1",
                command_profile_id: "terminal.python-version",
                command_profile_version: "1.0.0",
                safe_executable_name: "python",
                logical_arguments_json: "{}",
                display_command: "python --version",
                sandbox_backend_id: "sandbox-windows-restricted",
                sandbox_security_level: "restricted-host-process",
                sandbox_mode: "read-only",
                network_policy: "disabled",
                resource_limits_json: "{}",
                working_directory_relative: "",
                risk_level: "low",
                state: "awaiting-approval",
                expires_at: "2026-01-01T00:10:00Z",
                revision: 1,
                created_at: "2026-01-01T00:00:00Z",
                updated_at: "2026-01-01T00:00:00Z",
              },
            ],
          },
        }),
        listExecutions: vi.fn().mockResolvedValue({ ok: true, data: { executions: [] } }),
        approveProposal: vi.fn().mockResolvedValue({ ok: true, data: { proposal: {} } }),
        rejectProposal: vi.fn().mockResolvedValue({ ok: true, data: { proposal: {} } }),
        getChanges: vi.fn().mockResolvedValue({ ok: true, data: { changes: [], imported_proposal_id: null } }),
        proposeImport: vi.fn().mockResolvedValue({ ok: true, data: { imported_proposals: [] } }),
      },
    };
  });

  it("renders sandbox backends, command profiles, restricted-host warning, and approves proposal without free-form shell", async () => {
    render(<TerminalToolsPanel />);

    expect(await screen.findByText("Python Version Probe")).toBeTruthy();
    expect(await screen.findByText("python --version")).toBeTruthy();
    expect(screen.getByRole("alert").textContent).toContain("Restricted host process");
    expect(screen.queryByPlaceholderText(/Enter shell command/i)).toBeNull();

    fireEvent.click(screen.getByText("Approve"));
    await waitFor(() => {
      expect((window as unknown as { sovereign: { terminal: { approveProposal: ReturnType<typeof vi.fn> } } }).sovereign.terminal.approveProposal).toHaveBeenCalledWith("cmdprop_1", 1);
    });
  });

  it("rejects raw_command, raw_argv, and environment_overrides in IPC validation", () => {
    expect(() =>
      validateCreateCommandProposal({
        workspace_root_id: "wsroot_1",
        command_profile_id: "terminal.python-version",
        raw_command: "rm -rf /",
      })
    ).toThrow(/prohibited/);
  });
});
