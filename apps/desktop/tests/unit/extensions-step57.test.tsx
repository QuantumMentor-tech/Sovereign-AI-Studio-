// @vitest-environment jsdom
import React from "react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { ExtensionsPanel } from "../../src/renderer/tools/extensions-panel.js";
import {
  validateExtensionId,
  validateExtensionRevision,
} from "../../src/main/extensions/extension-validation.js";
import { PluginPackageTokenStore } from "../../src/main/extensions/plugin-token-store.js";

afterEach(() => {
  cleanup();
  delete (window as unknown as { sovereign?: unknown }).sovereign;
});

describe("Step 57: MCP, Plugin, Permission, and Audit UI & validation", () => {
  it("validates extension IDs, revisions, and single-use plugin selection tokens", () => {
    expect(validateExtensionId("org.sovereign.sample", "pluginId")).toBe("org.sovereign.sample");
    expect(() => validateExtensionId("../evil", "pluginId")).toThrow();
    expect(validateExtensionRevision(1)).toBe(1);
    expect(() => validateExtensionRevision(0)).toThrow();

    const store = new PluginPackageTokenStore();
    const issued = store.issue("C:\\private\\sample.sovplugin", "sample.sovplugin", 1024);
    expect(JSON.stringify(issued)).not.toContain("C:\\private");
    expect(store.resolve(issued.selection_token, true)).toBe("C:\\private\\sample.sovplugin");
    expect(() => store.resolve(issued.selection_token, true)).toThrow();
  });

  it("renders MCP servers, plugins, quarantine, audit, and enables plugin without Install-and-Run controls", async () => {
    const enableMock = vi.fn().mockResolvedValue({
      ok: true,
      data: { plugin: { plugin_id: "org.sovereign.sample", state: "enabled" } },
    });

    (window as unknown as { sovereign: unknown }).sovereign = {
      extensions: {
        getPolicies: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            framework_version: "1.0.0",
            supported_mcp_versions: ["2026-07-28", "2025-11-25"],
            available_plugin_runtimes: ["declarative", "mcp-server-package"],
            sampling_enabled: false,
            automatic_resource_ingestion: false,
            renderer_plugin_injection: false,
            in_process_plugins: false,
            plugins_enabled_by_default: false,
          },
        }),
        listQuarantine: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            quarantine: [
              {
                quarantine_id: "equar_1",
                subject_kind: "plugin",
                subject_id: "org.sovereign.unsigned",
                display_name: "Unsigned Test",
                reason: "Missing signature",
                signature_state: "missing-signature",
                validation_failures: ["missing-signature"],
                requested_permissions: [],
                package_checksum: "abc",
                status: "quarantined",
                created_at: "2026-12-01T00:00:00Z",
              },
            ],
          },
        }),
        listAudit: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            events: [
              {
                audit_event_id: "eaud_1",
                event_type: "plugin installed",
                subject_kind: "plugin",
                subject_id: "org.sovereign.sample",
                metadata: {},
                created_at: "2026-12-01T00:00:00Z",
              },
            ],
          },
        }),
      },
      mcp: {
        listServers: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            servers: [
              {
                mcp_server_id: "srv_1",
                display_name: "Remote Docs MCP",
                description: "Docs",
                protocol_version: "2026-07-28",
                transport_type: "https-remote",
                trust_state: "quarantined",
                lifecycle_state: "disabled",
                capabilities: {},
                tool_count: 2,
                resource_count: 1,
                prompt_count: 0,
                permission_profile: ["mcp.tools.discover"],
                sandbox_profile: "restricted",
                remote_origin: "https://mcp.example.com",
                revision: 1,
                created_at: "2026-12-01T00:00:00Z",
                updated_at: "2026-12-01T00:00:00Z",
                last_connected_at: null,
              },
            ],
          },
        }),
      },
      plugins: {
        list: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            plugins: [
              {
                plugin_id: "org.sovereign.sample",
                display_name: "Sample Plugin",
                description: "Safe",
                publisher: "sovereign.pub",
                license: "MIT",
                runtime_type: "declarative",
                signature_state: "trusted-publisher-signature",
                state: "disabled",
                package_checksum: "abc",
                manifest_checksum: "def",
                current_version: "1.0.0",
                risk_level: "low",
                permissions: ["extension.metadata.read"],
                sandbox_profile: "restricted",
                revision: 1,
                created_at: "2026-12-01T00:00:00Z",
                updated_at: "2026-12-01T00:00:00Z",
              },
            ],
          },
        }),
        enable: enableMock,
        disable: vi.fn(),
        revoke: vi.fn(),
      },
    };

    render(<ExtensionsPanel />);

    await waitFor(() => {
      expect(screen.getByText(/Remote Docs MCP/)).toBeTruthy();
      expect(screen.getByText(/\[External Network\]/)).toBeTruthy();
      expect(screen.getByText(/Sample Plugin/)).toBeTruthy();
      expect(screen.getByText(/Unsigned Test/)).toBeTruthy();
      expect(screen.getByText(/plugin installed/)).toBeTruthy();
    });

    fireEvent.click(screen.getByText("Enable"));
    await waitFor(() => {
      expect(enableMock).toHaveBeenCalledWith("org.sovereign.sample", { expected_revision: 1 });
    });

    const text = document.body.textContent ?? "";
    expect(text).not.toMatch(/\b(Install and Run|Load Module|Inject Renderer|Allow Everything)\b/);
  });
});
