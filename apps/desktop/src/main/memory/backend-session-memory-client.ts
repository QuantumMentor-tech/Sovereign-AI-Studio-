import type { SessionMemoryConflictRecord } from "../../shared/memory-conflict-contracts.js";
import type { SessionContextPreview } from "../../shared/session-context-contracts.js";
import type {
  SessionMemoryCandidateRecord,
  SessionMemoryItemRecord,
  SessionMemorySettings,
} from "../../shared/session-memory-contracts.js";
import type { SessionSummaryRecord } from "../../shared/session-summary-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface SessionMemoryBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendSessionMemoryClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<SessionMemoryBridgeResult<T>> {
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

  getSettings(sessionId: string) {
    return this.requestJson<{ settings: SessionMemorySettings }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/settings`
    );
  }

  updateSettings(sessionId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ settings: SessionMemorySettings }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/settings`,
      { method: "PUT", body: JSON.stringify(payload) }
    );
  }

  listItems(sessionId: string, status?: string) {
    const qs = status ? `?status=${encodeURIComponent(status)}` : "";
    return this.requestJson<{ items: SessionMemoryItemRecord[] }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/items${qs}`
    );
  }

  getItem(sessionId: string, memoryItemId: string) {
    return this.requestJson<{ item: SessionMemoryItemRecord }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/items/${encodeURIComponent(memoryItemId)}`
    );
  }

  extractCandidates(sessionId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ candidates: SessionMemoryCandidateRecord[] }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/candidates/extract`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  listCandidates(sessionId: string, status?: string) {
    const qs = status ? `?status=${encodeURIComponent(status)}` : "";
    return this.requestJson<{ candidates: SessionMemoryCandidateRecord[] }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/candidates${qs}`
    );
  }

  approveCandidate(sessionId: string, candidateId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ item: SessionMemoryItemRecord }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/candidates/${encodeURIComponent(candidateId)}/approve`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  rejectCandidate(sessionId: string, candidateId: string, expectedRevision: number) {
    return this.requestJson<{ candidate: SessionMemoryCandidateRecord }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/candidates/${encodeURIComponent(candidateId)}/reject`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  updateItem(sessionId: string, memoryItemId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ item: SessionMemoryItemRecord }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/items/${encodeURIComponent(memoryItemId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  deleteItem(sessionId: string, memoryItemId: string, expectedRevision: number) {
    return this.requestJson<{ item: SessionMemoryItemRecord }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/items/${encodeURIComponent(memoryItemId)}/delete`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  markContradicted(sessionId: string, memoryItemId: string, expectedRevision: number) {
    return this.requestJson<{ item: SessionMemoryItemRecord }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/items/${encodeURIComponent(memoryItemId)}/mark-contradicted`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  listSummaries(sessionId: string) {
    return this.requestJson<{ summaries: SessionSummaryRecord[] }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/summaries`
    );
  }

  createSummary(sessionId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ summary: SessionSummaryRecord }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/summaries`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  compact(sessionId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ compaction: unknown; summary: SessionSummaryRecord }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/compactions`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  previewContext(sessionId: string) {
    return this.requestJson<SessionContextPreview>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/context-preview`
    );
  }

  listConflicts(sessionId: string) {
    return this.requestJson<{ conflicts: SessionMemoryConflictRecord[] }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/conflicts`
    );
  }

  resolveConflict(sessionId: string, conflictId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ conflict: SessionMemoryConflictRecord }>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/conflicts/${encodeURIComponent(conflictId)}/resolve`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  exportMemory(sessionId: string, exportFormat: string) {
    return this.requestJson<Record<string, unknown>>(
      `/api/v1/sessions/${encodeURIComponent(sessionId)}/memory/export`,
      { method: "POST", body: JSON.stringify({ export_format: exportFormat }) }
    );
  }
}
