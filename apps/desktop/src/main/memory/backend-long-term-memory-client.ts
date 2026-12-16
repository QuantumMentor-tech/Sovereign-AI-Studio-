import type {
  LongTermMemoryConflictRecord,
  LongTermMemoryItemRecord,
  LongTermMemoryRevisionRecord,
  LongTermMemorySettings,
} from "../../shared/long-term-memory-contracts.js";
import type {
  LongTermMemoryPromotionRecord,
  PromoteFromSessionResult,
} from "../../shared/memory-promotion-contracts.js";
import type {
  LongTermMemorySelectionResult,
  LongTermMemoryUseRecord,
} from "../../shared/memory-use-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface LongTermMemoryBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendLongTermMemoryClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<LongTermMemoryBridgeResult<T>> {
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

  getSettings(userProfileId = "default") {
    return this.requestJson<LongTermMemorySettings>(
      `/api/v1/memory/long-term/settings?user_profile_id=${encodeURIComponent(userProfileId)}`
    );
  }

  updateSettings(payload: Record<string, unknown>) {
    return this.requestJson<LongTermMemorySettings>("/api/v1/memory/long-term/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  }

  listItems(userProfileId = "default", filters?: Record<string, string | boolean | undefined>) {
    const params = new URLSearchParams({ user_profile_id: userProfileId });
    if (filters) {
      for (const [k, v] of Object.entries(filters)) {
        if (v !== undefined && v !== "") params.set(k, String(v));
      }
    }
    return this.requestJson<{ items: LongTermMemoryItemRecord[]; count: number }>(
      `/api/v1/memory/long-term/items?${params.toString()}`
    );
  }

  createItem(payload: Record<string, unknown>) {
    return this.requestJson<LongTermMemoryItemRecord>("/api/v1/memory/long-term/items", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getItem(longTermMemoryId: string) {
    return this.requestJson<LongTermMemoryItemRecord>(
      `/api/v1/memory/long-term/items/${encodeURIComponent(longTermMemoryId)}`
    );
  }

  updateItem(longTermMemoryId: string, payload: Record<string, unknown>) {
    return this.requestJson<LongTermMemoryItemRecord>(
      `/api/v1/memory/long-term/items/${encodeURIComponent(longTermMemoryId)}`,
      { method: "PUT", body: JSON.stringify(payload) }
    );
  }

  archiveItem(longTermMemoryId: string, expectedRevision?: number) {
    return this.requestJson<LongTermMemoryItemRecord>(
      `/api/v1/memory/long-term/items/${encodeURIComponent(longTermMemoryId)}/archive`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision ?? null }) }
    );
  }

  restoreItem(longTermMemoryId: string, expectedRevision?: number) {
    return this.requestJson<LongTermMemoryItemRecord>(
      `/api/v1/memory/long-term/items/${encodeURIComponent(longTermMemoryId)}/restore`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision ?? null }) }
    );
  }

  deleteItem(longTermMemoryId: string, expectedRevision?: number) {
    const q = expectedRevision ? `?expected_revision=${expectedRevision}` : "";
    return this.requestJson<LongTermMemoryItemRecord>(
      `/api/v1/memory/long-term/items/${encodeURIComponent(longTermMemoryId)}${q}`,
      { method: "DELETE" }
    );
  }

  deleteAll(userProfileId: string, confirmPhrase: string) {
    return this.requestJson<{ user_profile_id: string; deleted_count: number }>(
      "/api/v1/memory/long-term/delete-all",
      {
        method: "POST",
        body: JSON.stringify({ user_profile_id: userProfileId, confirm_phrase: confirmPhrase }),
      }
    );
  }

  listRevisions(longTermMemoryId: string) {
    return this.requestJson<{ revisions: LongTermMemoryRevisionRecord[]; count: number }>(
      `/api/v1/memory/long-term/items/${encodeURIComponent(longTermMemoryId)}/revisions`
    );
  }

  listSources(longTermMemoryId: string) {
    return this.requestJson<{ sources: Array<Record<string, unknown>>; count: number }>(
      `/api/v1/memory/long-term/items/${encodeURIComponent(longTermMemoryId)}/sources`
    );
  }

  promoteFromSession(payload: Record<string, unknown>) {
    return this.requestJson<PromoteFromSessionResult>("/api/v1/memory/long-term/promote-from-session", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listPromotions(userProfileId = "default") {
    return this.requestJson<{ promotions: LongTermMemoryPromotionRecord[]; count: number }>(
      `/api/v1/memory/long-term/promotions?user_profile_id=${encodeURIComponent(userProfileId)}`
    );
  }

  listConflicts(userProfileId = "default", resolutionState?: string) {
    const params = new URLSearchParams({ user_profile_id: userProfileId });
    if (resolutionState) params.set("resolution_state", resolutionState);
    return this.requestJson<{ conflicts: LongTermMemoryConflictRecord[]; count: number }>(
      `/api/v1/memory/long-term/conflicts?${params.toString()}`
    );
  }

  resolveConflict(conflictId: string, payload: Record<string, unknown>) {
    return this.requestJson<LongTermMemoryConflictRecord>(
      `/api/v1/memory/long-term/conflicts/${encodeURIComponent(conflictId)}/resolve`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  selectContext(payload: Record<string, unknown>) {
    return this.requestJson<LongTermMemorySelectionResult>("/api/v1/memory/long-term/select-context", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listUseRecords(filters?: { user_profile_id?: string; session_id?: string }) {
    const params = new URLSearchParams();
    if (filters?.user_profile_id) params.set("user_profile_id", filters.user_profile_id);
    if (filters?.session_id) params.set("session_id", filters.session_id);
    const q = params.toString() ? `?${params.toString()}` : "";
    return this.requestJson<{ records: LongTermMemoryUseRecord[]; count: number }>(
      `/api/v1/memory/long-term/use-records${q}`
    );
  }

  exportMemories(userProfileId = "default", exportFormat = "json") {
    return this.requestJson<{ record: Record<string, unknown>; content: string }>(
      "/api/v1/memory/long-term/export",
      { method: "POST", body: JSON.stringify({ user_profile_id: userProfileId, export_format: exportFormat }) }
    );
  }

  previewImport(userProfileId = "default", content: string, importFormat = "json") {
    return this.requestJson<Record<string, unknown>>("/api/v1/memory/long-term/import/preview", {
      method: "POST",
      body: JSON.stringify({ user_profile_id: userProfileId, content, import_format: importFormat }),
    });
  }

  commitImport(userProfileId = "default", content: string, importFormat = "json") {
    return this.requestJson<Record<string, unknown>>("/api/v1/memory/long-term/import/commit", {
      method: "POST",
      body: JSON.stringify({ user_profile_id: userProfileId, content, import_format: importFormat }),
    });
  }
}
