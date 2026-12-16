import type {
  MarketingAgentSettings,
  MarketingAgentStatus,
} from "../../shared/marketing-agent-contracts.js";
import type { SeoAuditRecord } from "../../shared/seo-audit-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface MarketingAgentBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendMarketingAgentClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<MarketingAgentBridgeResult<T>> {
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

  getSettings(): Promise<MarketingAgentBridgeResult<MarketingAgentSettings>> {
    return this.requestJson("/api/v1/agents/marketing/settings");
  }

  updateSettings(
    payload: Record<string, unknown>
  ): Promise<MarketingAgentBridgeResult<MarketingAgentSettings>> {
    return this.requestJson("/api/v1/agents/marketing/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  }

  getStatus(): Promise<MarketingAgentBridgeResult<MarketingAgentStatus>> {
    return this.requestJson("/api/v1/agents/marketing/status");
  }

  enable(): Promise<MarketingAgentBridgeResult<MarketingAgentSettings>> {
    return this.requestJson("/api/v1/agents/marketing/enable", { method: "POST" });
  }

  disable(): Promise<MarketingAgentBridgeResult<MarketingAgentSettings>> {
    return this.requestJson("/api/v1/agents/marketing/disable", { method: "POST" });
  }

  listBrands(projectId?: string): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/marketing/brands${qs}`);
  }

  createBrand(payload: Record<string, unknown>): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/marketing/brands", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listAudiences(projectId?: string): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/marketing/audiences${qs}`);
  }

  createAudience(payload: Record<string, unknown>): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/marketing/audiences", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listSeoAudits(projectId?: string): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/marketing/seo-audits${qs}`);
  }

  createSeoAudit(payload: Record<string, unknown>): Promise<MarketingAgentBridgeResult<SeoAuditRecord>> {
    return this.requestJson("/api/v1/agents/marketing/seo-audits", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getSeoAudit(auditId: string): Promise<MarketingAgentBridgeResult<SeoAuditRecord>> {
    return this.requestJson(`/api/v1/agents/marketing/seo-audits/${encodeURIComponent(auditId)}`);
  }

  listKeywordPlans(projectId?: string): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/marketing/keyword-plans${qs}`);
  }

  createKeywordPlan(payload: Record<string, unknown>): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/marketing/keyword-plans", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listContentBriefs(projectId?: string): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/marketing/content-briefs${qs}`);
  }

  createContentBrief(payload: Record<string, unknown>): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/marketing/content-briefs", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listCampaigns(projectId?: string): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/marketing/campaigns${qs}`);
  }

  createCampaign(payload: Record<string, unknown>): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/marketing/campaigns", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listCalendars(projectId?: string): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/marketing/calendars${qs}`);
  }

  createCalendar(payload: Record<string, unknown>): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/marketing/calendars", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listAnalytics(projectId?: string): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/marketing/analytics${qs}`);
  }

  createAnalytics(payload: Record<string, unknown>): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/marketing/analytics", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listExperiments(projectId?: string): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/marketing/experiments${qs}`);
  }

  createExperiment(payload: Record<string, unknown>): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson("/api/v1/agents/marketing/experiments", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  reviewArtifact(artifactId: string): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(`/api/v1/agents/marketing/artifacts/${encodeURIComponent(artifactId)}/review`, {
      method: "POST",
    });
  }

  exportArtifact(artifactId: string, payload: Record<string, unknown>): Promise<MarketingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(`/api/v1/agents/marketing/artifacts/${encodeURIComponent(artifactId)}/export`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  cancelTask(taskId: string): Promise<MarketingAgentBridgeResult<Record<string, string>>> {
    return this.requestJson(`/api/v1/agents/marketing/tasks/${encodeURIComponent(taskId)}/cancel`, {
      method: "POST",
    });
  }
}
