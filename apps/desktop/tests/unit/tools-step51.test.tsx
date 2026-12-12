// @vitest-environment jsdom
import React from "react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";

import { ToolsProvider } from "../../src/renderer/tools/tools-context";
import { ToolsView } from "../../src/renderer/tools/tools-view";
import { validateToolId } from "../../src/main/tools/tool-validation";

const mockTool = {
  tool_id: "system.tool-registry-status",
  display_name: "Tool Registry Status",
  description: "Returns sanitized unified tool registry health.",
  category: "system",
  current_version: "1.0.0",
  protocol_version: "1.0",
  status: "disabled",
  enabled: false,
  revision: 1,
  risk_level: "low",
  side_effect_class: "none",
  sandbox_profile: "backend-process",
  capabilities: ["registry-inspection"],
  required_permissions: ["tool.registry.read", "tool.invoke"],
  idempotency: "idempotent",
  rollback_support: "not-required",
  cancellation_policy: "not-needed",
  timeout_policy: { default_timeout_seconds: 5, maximum_timeout_seconds: 10 },
  created_by: "sovereign-built-in",
  manifest: { tool_id: "system.tool-registry-status", tool_protocol_version: "1.0" },
};

describe("Step 51 Tools Registry View", () => {
  beforeEach(() => {
    (window as unknown as { sovereign: unknown }).sovereign = {
      tools: {
        list: vi.fn().mockResolvedValue({ ok: true, data: { tools: [mockTool] } }),
        get: vi.fn().mockResolvedValue({ ok: true, data: { tool: mockTool } }),
        listVersions: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            versions: [
              {
                tool_version_id: "tv_1",
                tool_id: "system.tool-registry-status",
                version: "1.0.0",
                protocol_version: "1.0",
                manifest_json: "{}",
                manifest_checksum: "a".repeat(64),
                status: "active",
                created_at: "2026-01-01T00:00:00Z",
                superseded_at: null,
              },
            ],
          },
        }),
        getCompatibility: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            compatibility: {
              compatibility_id: "tc_1",
              tool_id: "system.tool-registry-status",
              version: "1.0.0",
              status: "compatible",
              reasons_json: "[]",
              evaluated_at: "2026-01-01T00:00:00Z",
            },
          },
        }),
        enable: vi.fn().mockResolvedValue({ ok: true, data: { tool: { ...mockTool, enabled: true, status: "available" } } }),
        disable: vi.fn().mockResolvedValue({ ok: true, data: { tool: mockTool } }),
        validate: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            validation: {
              validation_id: "val_1",
              tool_id: "system.tool-registry-status",
              version: "1.0.0",
              valid: true,
              checksum_matched: true,
              errors_json: "[]",
              validated_at: "2026-01-01T00:00:00Z",
            },
          },
        }),
        getProtocol: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            tool_protocol_version: "1.0",
            supported_major: 1,
            active_executor_kinds: ["built-in-python"],
            active_permissions: ["tool.registry.read", "tool.invoke"],
          },
        }),
        getRegistryHealth: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            health: {
              protocol_version: "1.0",
              total_tools: 1,
              enabled_tools: 0,
              valid_tools: 1,
              invalid_tools: 0,
              unavailable_tools: 0,
              health_status: "healthy",
            },
          },
        }),
        getInvocation: vi.fn(),
      },
    };
  });

  it("renders tool registry, inspects tool details, enables tool, and has no direct invoke button", async () => {
    render(
      <ToolsProvider>
        <ToolsView />
      </ToolsProvider>
    );

    const item = await screen.findByText("Tool Registry Status");
    fireEvent.click(item);

    await waitFor(() => {
      expect(screen.getByText(/backend-process/)).toBeTruthy();
      expect(screen.getByText(/compatible/)).toBeTruthy();
    });

    // No direct invoke control in UI
    expect(screen.queryByText(/Invoke Tool/i)).toBeNull();

    fireEvent.click(screen.getByText("Enable Tool"));
    await waitFor(() => {
      expect((window as unknown as { sovereign: { tools: { enable: ReturnType<typeof vi.fn> } } }).sovereign.tools.enable).toHaveBeenCalledWith("system.tool-registry-status", 1);
    });
  });

  it("rejects invalid toolId in IPC validation", () => {
    expect(() => validateToolId("x")).toThrow(/Invalid toolId/);
  });
});
