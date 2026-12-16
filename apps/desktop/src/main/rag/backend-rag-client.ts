import type {
  RagCitationRecord,
  RagClaimRecord,
  RagValidationRecord,
} from "../../shared/rag-citation-contracts.js";
import type { RagContextBlockRecord } from "../../shared/rag-context-contracts.js";
import type { RagRunRecord, RagSettings } from "../../shared/rag-contracts.js";
import type { RagEvidenceBlockRecord } from "../../shared/rag-evidence-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface RagBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendRagClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(path: string, init?: RequestInit): Promise<RagBridgeResult<T>> {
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

  getSettings() {
    return this.requestJson<RagSettings>("/api/v1/rag/settings");
  }

  updateSettings(payload: Record<string, unknown>) {
    return this.requestJson<RagSettings>("/api/v1/rag/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  }

  previewContext(payload: Record<string, unknown>) {
    return this.requestJson<Record<string, unknown>>("/api/v1/rag/context-preview", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  createRun(payload: Record<string, unknown>) {
    return this.requestJson<Record<string, unknown>>("/api/v1/rag/runs", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listRuns(query?: Record<string, string | undefined>) {
    const params = new URLSearchParams();
    if (query) {
      for (const [k, v] of Object.entries(query)) {
        if (v) params.set(k, v);
      }
    }
    const q = params.toString() ? `?${params.toString()}` : "";
    return this.requestJson<{ runs: RagRunRecord[]; count: number }>(`/api/v1/rag/runs${q}`);
  }

  getRun(ragRunId: string) {
    return this.requestJson<RagRunRecord>(`/api/v1/rag/runs/${encodeURIComponent(ragRunId)}`);
  }

  cancelRun(ragRunId: string) {
    return this.requestJson<RagRunRecord>(`/api/v1/rag/runs/${encodeURIComponent(ragRunId)}/cancel`, {
      method: "POST",
      body: "{}",
    });
  }

  getEvidence(ragRunId: string) {
    return this.requestJson<{ evidence: RagEvidenceBlockRecord[]; count: number }>(
      `/api/v1/rag/runs/${encodeURIComponent(ragRunId)}/evidence`
    );
  }

  getContext(ragRunId: string) {
    return this.requestJson<{ context_blocks: RagContextBlockRecord[]; count: number }>(
      `/api/v1/rag/runs/${encodeURIComponent(ragRunId)}/context`
    );
  }

  getClaims(ragRunId: string) {
    return this.requestJson<{ claims: RagClaimRecord[]; count: number }>(
      `/api/v1/rag/runs/${encodeURIComponent(ragRunId)}/claims`
    );
  }

  getCitations(ragRunId: string) {
    return this.requestJson<{ citations: RagCitationRecord[]; count: number }>(
      `/api/v1/rag/runs/${encodeURIComponent(ragRunId)}/citations`
    );
  }

  getValidation(ragRunId: string) {
    return this.requestJson<RagValidationRecord>(
      `/api/v1/rag/runs/${encodeURIComponent(ragRunId)}/validation`
    );
  }

  approveExternalTransfer(ragRunId: string, payload: Record<string, unknown>) {
    return this.requestJson<Record<string, unknown>>(
      `/api/v1/rag/runs/${encodeURIComponent(ragRunId)}/external-transfer/approve`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  rejectExternalTransfer(ragRunId: string) {
    return this.requestJson<RagRunRecord>(
      `/api/v1/rag/runs/${encodeURIComponent(ragRunId)}/external-transfer/reject`,
      { method: "POST", body: "{}" }
    );
  }

  exportEvidence(ragRunId: string, exportFormat = "json") {
    return this.requestJson<{ record: Record<string, unknown>; content: string }>(
      `/api/v1/rag/runs/${encodeURIComponent(ragRunId)}/export-evidence`,
      { method: "POST", body: JSON.stringify({ export_format: exportFormat }) }
    );
  }
}
