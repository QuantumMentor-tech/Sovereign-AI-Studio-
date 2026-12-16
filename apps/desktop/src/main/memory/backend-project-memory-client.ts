import type { ProjectArchitectureDecisionRecord } from "../../shared/project-decision-contracts.js";
import type {
  ProjectMemoryConflictRecord,
  ProjectMemoryItemRecord,
  ProjectMemorySettings,
  ProjectMemoryUseRecord,
} from "../../shared/project-memory-contracts.js";
import type { ProjectMemoryStalenessCheckRecord } from "../../shared/project-memory-staleness-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface ProjectMemoryBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendProjectMemoryClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(path: string, init?: RequestInit): Promise<ProjectMemoryBridgeResult<T>> {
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
          : `Request failed with status ${resp.status}`;
      return { ok: false, error: detail };
    }
    return { ok: true, data: parsed as T };
  }

  getSettings(projectId: string) {
    return this.requestJson<ProjectMemorySettings>(`/api/v1/projects/${encodeURIComponent(projectId)}/memory/settings`);
  }

  updateSettings(projectId: string, payload: Record<string, unknown>) {
    return this.requestJson<ProjectMemorySettings>(`/api/v1/projects/${encodeURIComponent(projectId)}/memory/settings`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  }

  listItems(projectId: string, filters?: Record<string, string | boolean | undefined>) {
    const params = new URLSearchParams();
    if (filters) {
      for (const [k, v] of Object.entries(filters)) {
        if (v !== undefined && v !== "") params.set(k, String(v));
      }
    }
    const q = params.toString() ? `?${params.toString()}` : "";
    return this.requestJson<{ items: ProjectMemoryItemRecord[]; count: number }>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/items${q}`
    );
  }

  createItem(projectId: string, payload: Record<string, unknown>) {
    return this.requestJson<ProjectMemoryItemRecord>(`/api/v1/projects/${encodeURIComponent(projectId)}/memory/items`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getItem(projectId: string, memoryId: string) {
    return this.requestJson<ProjectMemoryItemRecord>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/items/${encodeURIComponent(memoryId)}`
    );
  }

  updateItem(projectId: string, memoryId: string, payload: Record<string, unknown>) {
    return this.requestJson<ProjectMemoryItemRecord>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/items/${encodeURIComponent(memoryId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  deleteItem(projectId: string, memoryId: string, expectedRevision?: number) {
    return this.requestJson<ProjectMemoryItemRecord>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/items/${encodeURIComponent(memoryId)}/delete`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision ?? null }) }
    );
  }

  createPromotion(projectId: string, payload: Record<string, unknown>) {
    return this.requestJson<Record<string, unknown>>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/promotions`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  listPromotions(projectId: string) {
    return this.requestJson<{ promotions: Array<Record<string, unknown>>; count: number }>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/promotions`
    );
  }

  approvePromotion(projectId: string, promotionId: string) {
    return this.requestJson<Record<string, unknown>>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/promotions/${encodeURIComponent(promotionId)}/approve`,
      { method: "POST", body: "{}" }
    );
  }

  rejectPromotion(projectId: string, promotionId: string, reason = "rejected_by_user") {
    return this.requestJson<Record<string, unknown>>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/promotions/${encodeURIComponent(promotionId)}/reject`,
      { method: "POST", body: JSON.stringify({ reason }) }
    );
  }

  listDecisions(projectId: string, status?: string) {
    const q = status ? `?status=${encodeURIComponent(status)}` : "";
    return this.requestJson<{ decisions: ProjectArchitectureDecisionRecord[]; count: number }>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/decisions${q}`
    );
  }

  createDecision(projectId: string, payload: Record<string, unknown>) {
    return this.requestJson<ProjectArchitectureDecisionRecord>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/decisions`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  updateDecision(projectId: string, decisionId: string, payload: Record<string, unknown>) {
    return this.requestJson<ProjectArchitectureDecisionRecord>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/decisions/${encodeURIComponent(decisionId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  listConflicts(projectId: string, resolutionState?: string) {
    const q = resolutionState ? `?resolution_state=${encodeURIComponent(resolutionState)}` : "";
    return this.requestJson<{ conflicts: ProjectMemoryConflictRecord[]; count: number }>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/conflicts${q}`
    );
  }

  resolveConflict(projectId: string, conflictId: string, payload: Record<string, unknown>) {
    return this.requestJson<ProjectMemoryConflictRecord>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/conflicts/${encodeURIComponent(conflictId)}/resolve`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  checkStaleness(projectId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ checks: ProjectMemoryStalenessCheckRecord[]; count: number }>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/staleness/check`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  previewContext(projectId: string, payload: Record<string, unknown>) {
    return this.requestJson<Record<string, unknown>>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/context-preview`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  listUseRecords(projectId: string, sessionId?: string) {
    const q = sessionId ? `?session_id=${encodeURIComponent(sessionId)}` : "";
    return this.requestJson<{ records: ProjectMemoryUseRecord[]; count: number }>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/use-records${q}`
    );
  }

  exportProjectMemory(projectId: string, exportFormat = "json") {
    return this.requestJson<{ record: Record<string, unknown>; content: string }>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/export`,
      { method: "POST", body: JSON.stringify({ export_format: exportFormat }) }
    );
  }

  previewImport(projectId: string, payload: Record<string, unknown>) {
    return this.requestJson<Record<string, unknown>>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/import/preview`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  applyImport(projectId: string, payload: Record<string, unknown>) {
    return this.requestJson<Record<string, unknown>>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/memory/import/apply`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }
}
