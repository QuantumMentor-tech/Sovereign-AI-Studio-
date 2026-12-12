import type {
  ToolCompatibilityRecord,
  ToolInvocationRecord,
  ToolRegistryHealth,
  ToolSummary,
  ToolValidationRecord,
} from "../../shared/tool-contracts.js";
import type { ToolVersionRecord } from "../../shared/tool-manifest-contracts.js";
import type { ToolProtocolInfo } from "../../shared/tool-protocol-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface ToolBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendToolClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<ToolBridgeResult<T>> {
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
      const detail = body.detail as Record<string, unknown> | undefined;
      const msg =
        (detail && typeof detail.message === "string" ? detail.message : null) ??
        `Tool request failed with status ${resp.status}`;
      return { ok: false, error: msg };
    }
    return { ok: true, data: body as T };
  }

  async listTools(): Promise<ToolBridgeResult<{ tools: ToolSummary[] }>> {
    return this.requestJson("/api/v1/tools");
  }

  async getTool(toolId: string): Promise<ToolBridgeResult<{ tool: ToolSummary }>> {
    return this.requestJson(`/api/v1/tools/${encodeURIComponent(toolId)}`);
  }

  async listVersions(toolId: string): Promise<ToolBridgeResult<{ versions: ToolVersionRecord[] }>> {
    return this.requestJson(`/api/v1/tools/${encodeURIComponent(toolId)}/versions`);
  }

  async getCompatibility(
    toolId: string
  ): Promise<ToolBridgeResult<{ compatibility: ToolCompatibilityRecord }>> {
    return this.requestJson(`/api/v1/tools/${encodeURIComponent(toolId)}/compatibility`);
  }

  async enableTool(
    toolId: string,
    expectedRevision: number
  ): Promise<ToolBridgeResult<{ tool: ToolSummary }>> {
    return this.requestJson(`/api/v1/tools/${encodeURIComponent(toolId)}/enable`, {
      method: "POST",
      body: JSON.stringify({ expected_revision: expectedRevision }),
    });
  }

  async disableTool(
    toolId: string,
    expectedRevision: number
  ): Promise<ToolBridgeResult<{ tool: ToolSummary }>> {
    return this.requestJson(`/api/v1/tools/${encodeURIComponent(toolId)}/disable`, {
      method: "POST",
      body: JSON.stringify({ expected_revision: expectedRevision }),
    });
  }

  async validateTool(toolId: string): Promise<ToolBridgeResult<{ validation: ToolValidationRecord }>> {
    return this.requestJson(`/api/v1/tools/${encodeURIComponent(toolId)}/validate`, {
      method: "POST",
    });
  }

  async getProtocol(): Promise<ToolBridgeResult<ToolProtocolInfo>> {
    return this.requestJson("/api/v1/tool-protocol");
  }

  async getRegistryHealth(): Promise<ToolBridgeResult<{ health: ToolRegistryHealth }>> {
    return this.requestJson("/api/v1/tool-registry/health");
  }

  async getInvocation(
    invocationId: string
  ): Promise<ToolBridgeResult<{ invocation: ToolInvocationRecord }>> {
    return this.requestJson(`/api/v1/tool-invocations/${encodeURIComponent(invocationId)}`);
  }
}
