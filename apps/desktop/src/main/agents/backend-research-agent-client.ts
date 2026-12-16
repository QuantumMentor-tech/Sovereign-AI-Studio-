import type {
  ResearchAgentSettings,
  ResearchAgentStatus,
} from "../../shared/research-agent-contracts.js";
import type { ResearchProjectRecord } from "../../shared/research-project-contracts.js";
import type { ResearchSourceRecord } from "../../shared/research-source-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface ResearchAgentBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendResearchAgentClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<ResearchAgentBridgeResult<T>> {
    const cfg = this.getConfig();
    if (!cfg) return { ok: false, error: "Backend is not ready." };
    const headers: Record<string, string> = {
      Authorization: `Bearer ${cfg.token}`,
      "Content-Type": "application/json",
    };
    const resp = await fetch(`${cfg.baseUrl}${path}`, {
      ...init,
      headers: {
        ...headers,
        ...(init?.headers as Record<string, string> | undefined),
      },
    });
    const text = await resp.text();
    let parsed: unknown = null;
    try {
      parsed = text ? JSON.parse(text) : null;
    } catch {
      parsed = null;
    }
    if (!resp.ok) {
      const detail =
        parsed && typeof parsed === "object" && "detail" in parsed
          ? String((parsed as { detail: unknown }).detail)
          : `HTTP ${resp.status}`;
      return { ok: false, error: detail };
    }
    return { ok: true, data: parsed as T };
  }

  getSettings(): Promise<ResearchAgentBridgeResult<ResearchAgentSettings>> {
    return this.requestJson("/api/v1/agents/research/settings");
  }

  updateSettings(
    payload: Record<string, unknown>
  ): Promise<ResearchAgentBridgeResult<ResearchAgentSettings>> {
    return this.requestJson("/api/v1/agents/research/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  }

  getStatus(): Promise<ResearchAgentBridgeResult<ResearchAgentStatus>> {
    return this.requestJson("/api/v1/agents/research/status");
  }

  enable(): Promise<ResearchAgentBridgeResult<ResearchAgentSettings>> {
    return this.requestJson("/api/v1/agents/research/enable", { method: "POST" });
  }

  disable(): Promise<ResearchAgentBridgeResult<ResearchAgentSettings>> {
    return this.requestJson("/api/v1/agents/research/disable", { method: "POST" });
  }

  listProjects(
    projectId?: string
  ): Promise<ResearchAgentBridgeResult<{ projects: ResearchProjectRecord[] }>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/research/projects${qs}`);
  }

  createProject(
    payload: Record<string, unknown>
  ): Promise<ResearchAgentBridgeResult<ResearchProjectRecord>> {
    return this.requestJson("/api/v1/agents/research/projects", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getProject(
    projectId: string
  ): Promise<ResearchAgentBridgeResult<ResearchProjectRecord>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}`
    );
  }

  updateProject(
    projectId: string,
    payload: Record<string, unknown>
  ): Promise<ResearchAgentBridgeResult<ResearchProjectRecord>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  getPlan(projectId: string): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/plan`
    );
  }

  createPlan(
    projectId: string,
    payload: Record<string, unknown>
  ): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/plan`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  approvePlan(projectId: string): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/plan/approve`,
      { method: "POST" }
    );
  }

  listSources(
    projectId: string
  ): Promise<ResearchAgentBridgeResult<{ sources: ResearchSourceRecord[] }>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/sources`
    );
  }

  discoverSources(
    projectId: string,
    payload: Record<string, unknown>
  ): Promise<ResearchAgentBridgeResult<{ sources: ResearchSourceRecord[] }>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/sources/discover`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  acceptSource(
    sourceId: string,
    reason?: string
  ): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/sources/${encodeURIComponent(sourceId)}/accept`,
      { method: "POST", body: JSON.stringify({ reason }) }
    );
  }

  rejectSource(
    sourceId: string,
    reason?: string
  ): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/sources/${encodeURIComponent(sourceId)}/reject`,
      { method: "POST", body: JSON.stringify({ reason }) }
    );
  }

  listEvidence(projectId: string): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/evidence`
    );
  }

  listClaims(projectId: string): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/claims`
    );
  }

  listContradictions(
    projectId: string
  ): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/contradictions`
    );
  }

  listGaps(projectId: string): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/gaps`
    );
  }

  synthesize(
    projectId: string,
    payload: Record<string, unknown>
  ): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/synthesize`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  listReports(projectId: string): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/projects/${encodeURIComponent(projectId)}/reports`
    );
  }

  exportReport(
    reportId: string,
    payload: Record<string, unknown>
  ): Promise<ResearchAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/research/reports/${encodeURIComponent(reportId)}/export`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  cancelTask(taskId: string): Promise<ResearchAgentBridgeResult<Record<string, string>>> {
    return this.requestJson(
      `/api/v1/agents/research/tasks/${encodeURIComponent(taskId)}/cancel`,
      { method: "POST" }
    );
  }
}
