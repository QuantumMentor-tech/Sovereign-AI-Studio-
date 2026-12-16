import type {
  WritingAgentSettings,
  WritingAgentStatus,
} from "../../shared/writing-agent-contracts.js";
import type { DraftRecord } from "../../shared/writing-draft-contracts.js";
import type { OutlineRecord } from "../../shared/writing-outline-contracts.js";
import type { WritingProjectRecord } from "../../shared/writing-project-contracts.js";
import type { WritingEditorialReview } from "../../shared/writing-review-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface WritingAgentBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendWritingAgentClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<WritingAgentBridgeResult<T>> {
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

  getSettings(): Promise<WritingAgentBridgeResult<WritingAgentSettings>> {
    return this.requestJson("/api/v1/agents/writing/settings");
  }

  updateSettings(
    payload: Record<string, unknown>
  ): Promise<WritingAgentBridgeResult<WritingAgentSettings>> {
    return this.requestJson("/api/v1/agents/writing/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  }

  getStatus(): Promise<WritingAgentBridgeResult<WritingAgentStatus>> {
    return this.requestJson("/api/v1/agents/writing/status");
  }

  enable(): Promise<WritingAgentBridgeResult<WritingAgentSettings>> {
    return this.requestJson("/api/v1/agents/writing/enable", { method: "POST" });
  }

  disable(): Promise<WritingAgentBridgeResult<WritingAgentSettings>> {
    return this.requestJson("/api/v1/agents/writing/disable", { method: "POST" });
  }

  listProjects(
    projectId?: string
  ): Promise<WritingAgentBridgeResult<{ projects: WritingProjectRecord[] }>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/writing/projects${qs}`);
  }

  createProject(
    payload: Record<string, unknown>
  ): Promise<WritingAgentBridgeResult<WritingProjectRecord>> {
    return this.requestJson("/api/v1/agents/writing/projects", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getProject(
    projectId: string
  ): Promise<WritingAgentBridgeResult<WritingProjectRecord>> {
    return this.requestJson(
      `/api/v1/agents/writing/projects/${encodeURIComponent(projectId)}`
    );
  }

  updateProject(
    projectId: string,
    payload: Record<string, unknown>
  ): Promise<WritingAgentBridgeResult<WritingProjectRecord>> {
    return this.requestJson(
      `/api/v1/agents/writing/projects/${encodeURIComponent(projectId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  getOutline(projectId: string): Promise<WritingAgentBridgeResult<OutlineRecord>> {
    return this.requestJson(
      `/api/v1/agents/writing/projects/${encodeURIComponent(projectId)}/outline`
    );
  }

  createOutline(
    projectId: string,
    payload: Record<string, unknown>
  ): Promise<WritingAgentBridgeResult<OutlineRecord>> {
    return this.requestJson(
      `/api/v1/agents/writing/projects/${encodeURIComponent(projectId)}/outline`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  updateOutline(
    projectId: string,
    payload: Record<string, unknown>
  ): Promise<WritingAgentBridgeResult<OutlineRecord>> {
    return this.requestJson(
      `/api/v1/agents/writing/projects/${encodeURIComponent(projectId)}/outline`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  approveOutline(projectId: string): Promise<WritingAgentBridgeResult<OutlineRecord>> {
    return this.requestJson(
      `/api/v1/agents/writing/projects/${encodeURIComponent(projectId)}/outline/approve`,
      { method: "POST" }
    );
  }

  listDrafts(
    projectId: string
  ): Promise<WritingAgentBridgeResult<{ drafts: DraftRecord[] }>> {
    return this.requestJson(
      `/api/v1/agents/writing/projects/${encodeURIComponent(projectId)}/drafts`
    );
  }

  createDraft(
    projectId: string,
    payload: Record<string, unknown>
  ): Promise<WritingAgentBridgeResult<DraftRecord>> {
    return this.requestJson(
      `/api/v1/agents/writing/projects/${encodeURIComponent(projectId)}/drafts`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  getDraft(draftId: string): Promise<WritingAgentBridgeResult<DraftRecord>> {
    return this.requestJson(
      `/api/v1/agents/writing/drafts/${encodeURIComponent(draftId)}`
    );
  }

  reviseDraft(
    draftId: string,
    payload: Record<string, unknown>
  ): Promise<WritingAgentBridgeResult<DraftRecord>> {
    return this.requestJson(
      `/api/v1/agents/writing/drafts/${encodeURIComponent(draftId)}/revise`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  reviewDraft(
    draftId: string
  ): Promise<WritingAgentBridgeResult<WritingEditorialReview>> {
    return this.requestJson(
      `/api/v1/agents/writing/drafts/${encodeURIComponent(draftId)}/review`,
      { method: "POST" }
    );
  }

  getClaims(
    draftId: string
  ): Promise<WritingAgentBridgeResult<{ claims: Record<string, unknown>[] }>> {
    return this.requestJson(
      `/api/v1/agents/writing/drafts/${encodeURIComponent(draftId)}/claims`
    );
  }

  getCitations(
    draftId: string
  ): Promise<WritingAgentBridgeResult<{ citations: Record<string, unknown>[] }>> {
    return this.requestJson(
      `/api/v1/agents/writing/drafts/${encodeURIComponent(draftId)}/citations`
    );
  }

  getEditorialReview(
    draftId: string
  ): Promise<WritingAgentBridgeResult<WritingEditorialReview>> {
    return this.requestJson(
      `/api/v1/agents/writing/drafts/${encodeURIComponent(draftId)}/editorial-review`
    );
  }

  exportDraft(
    draftId: string,
    payload: Record<string, unknown>
  ): Promise<WritingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/writing/drafts/${encodeURIComponent(draftId)}/export`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  cancelTask(taskId: string): Promise<WritingAgentBridgeResult<Record<string, string>>> {
    return this.requestJson(
      `/api/v1/agents/writing/tasks/${encodeURIComponent(taskId)}/cancel`,
      { method: "POST" }
    );
  }
}
