import type {
  ExtensionAuditEventRecord,
  ExtensionQuarantineRecord,
} from "../../shared/extension-audit-contracts.js";
import type { ExtensionPoliciesSummary } from "../../shared/extension-contracts.js";
import type { ExtensionPermissionGrantRecord } from "../../shared/extension-permission-contracts.js";
import type {
  McpNormalizedPromptRecord,
  McpNormalizedResourceRecord,
  McpNormalizedToolRecord,
  McpServerRecord,
} from "../../shared/mcp-contracts.js";
import type {
  PluginPackageRecord,
  PluginVersionRecord,
} from "../../shared/plugin-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface ExtensionBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendExtensionClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<ExtensionBridgeResult<T>> {
    const cfg = this.getConfig();
    if (!cfg) return { ok: false, error: "Backend is not ready." };
    const headers: Record<string, string> = {
      Authorization: `Bearer ${cfg.token}`,
      "Content-Type": "application/json",
    };
    const resp = await fetch(`${cfg.baseUrl}${path}`, {
      ...init,
      headers: { ...headers, ...(init?.headers as Record<string, string> | undefined) },
    });
    const body = (await resp.json().catch(() => ({}))) as Record<string, unknown>;
    if (!resp.ok) {
      const detail = body.detail as { message?: string } | undefined;
      return {
        ok: false,
        error: detail?.message || (typeof body.error === "string" ? body.error : `HTTP ${resp.status}`),
      };
    }
    return { ok: true, data: body as T };
  }

  getPolicies() {
    return this.requestJson<ExtensionPoliciesSummary>("/api/v1/extensions/policies");
  }

  listAudit(limit: number = 100) {
    return this.requestJson<{ events: ExtensionAuditEventRecord[] }>(
      `/api/v1/extensions/audit?limit=${limit}`
    );
  }

  listQuarantine() {
    return this.requestJson<{ quarantine: ExtensionQuarantineRecord[] }>(
      "/api/v1/extensions/quarantine"
    );
  }

  listMcpServers() {
    return this.requestJson<{ servers: McpServerRecord[] }>("/api/v1/mcp/servers");
  }

  registerMcpServer(payload: Record<string, unknown>) {
    return this.requestJson<{ server: McpServerRecord }>("/api/v1/mcp/servers/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getMcpServer(serverId: string) {
    return this.requestJson<{ server: McpServerRecord }>(
      `/api/v1/mcp/servers/${encodeURIComponent(serverId)}`
    );
  }

  validateMcpServer(serverId: string) {
    return this.requestJson<{ server: McpServerRecord }>(
      `/api/v1/mcp/servers/${encodeURIComponent(serverId)}/validate`,
      { method: "POST" }
    );
  }

  connectMcpServer(serverId: string) {
    return this.requestJson<{ server: McpServerRecord }>(
      `/api/v1/mcp/servers/${encodeURIComponent(serverId)}/connect`,
      { method: "POST" }
    );
  }

  disconnectMcpServer(serverId: string) {
    return this.requestJson<{ server: McpServerRecord }>(
      `/api/v1/mcp/servers/${encodeURIComponent(serverId)}/disconnect`,
      { method: "POST" }
    );
  }

  enableMcpServer(serverId: string, expectedRevision: number) {
    return this.requestJson<{ server: McpServerRecord }>(
      `/api/v1/mcp/servers/${encodeURIComponent(serverId)}/enable`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  disableMcpServer(serverId: string, expectedRevision: number) {
    return this.requestJson<{ server: McpServerRecord }>(
      `/api/v1/mcp/servers/${encodeURIComponent(serverId)}/disable`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  listMcpTools(serverId: string) {
    return this.requestJson<{ tools: McpNormalizedToolRecord[] }>(
      `/api/v1/mcp/servers/${encodeURIComponent(serverId)}/tools`
    );
  }

  listMcpResources(serverId: string) {
    return this.requestJson<{ resources: McpNormalizedResourceRecord[] }>(
      `/api/v1/mcp/servers/${encodeURIComponent(serverId)}/resources`
    );
  }

  listMcpPrompts(serverId: string) {
    return this.requestJson<{ prompts: McpNormalizedPromptRecord[] }>(
      `/api/v1/mcp/servers/${encodeURIComponent(serverId)}/prompts`
    );
  }

  inspectPluginPackage(packageBase64: string) {
    return this.requestJson<Record<string, unknown>>("/api/v1/plugins/inspect", {
      method: "POST",
      body: JSON.stringify({ package_base64: packageBase64 }),
    });
  }

  installPluginPackage(packageBase64: string) {
    return this.requestJson<{ plugin: PluginPackageRecord }>("/api/v1/plugins/install", {
      method: "POST",
      body: JSON.stringify({ package_base64: packageBase64 }),
    });
  }

  listPlugins() {
    return this.requestJson<{ plugins: PluginPackageRecord[] }>("/api/v1/plugins");
  }

  getPlugin(pluginId: string) {
    return this.requestJson<{ plugin: PluginPackageRecord }>(
      `/api/v1/plugins/${encodeURIComponent(pluginId)}`
    );
  }

  listPluginVersions(pluginId: string) {
    return this.requestJson<{ versions: PluginVersionRecord[] }>(
      `/api/v1/plugins/${encodeURIComponent(pluginId)}/versions`
    );
  }

  enablePlugin(pluginId: string, expectedRevision: number) {
    return this.requestJson<{ plugin: PluginPackageRecord }>(
      `/api/v1/plugins/${encodeURIComponent(pluginId)}/enable`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  disablePlugin(pluginId: string, expectedRevision: number) {
    return this.requestJson<{ plugin: PluginPackageRecord }>(
      `/api/v1/plugins/${encodeURIComponent(pluginId)}/disable`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  revokePlugin(pluginId: string, expectedRevision: number) {
    return this.requestJson<{ plugin: PluginPackageRecord }>(
      `/api/v1/plugins/${encodeURIComponent(pluginId)}/revoke`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  updatePlugin(pluginId: string, packageBase64: string, approvePermissionExpansion: boolean) {
    return this.requestJson<{ plugin: PluginPackageRecord }>(
      `/api/v1/plugins/${encodeURIComponent(pluginId)}/update`,
      {
        method: "POST",
        body: JSON.stringify({
          package_base64: packageBase64,
          approve_permission_expansion: approvePermissionExpansion,
        }),
      }
    );
  }

  uninstallPlugin(pluginId: string, expectedRevision: number) {
    return this.requestJson<{ plugin: PluginPackageRecord }>(
      `/api/v1/plugins/${encodeURIComponent(pluginId)}/uninstall`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  getPluginPermissions(pluginId: string) {
    return this.requestJson<{ permissions: ExtensionPermissionGrantRecord[] }>(
      `/api/v1/plugins/${encodeURIComponent(pluginId)}/permissions`
    );
  }
}
