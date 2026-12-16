import type { KnowledgeCollectionRecord } from "../../shared/knowledge-collection-contracts.js";
import type { IngestionJobRecord } from "../../shared/knowledge-ingestion-contracts.js";
import type {
  KnowledgeRevisionRecord,
  KnowledgeSectionRecord,
  KnowledgeTableRecord,
} from "../../shared/knowledge-revision-contracts.js";
import type { KnowledgeSourceRecord } from "../../shared/knowledge-source-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface KnowledgeBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendKnowledgeClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(path: string, init?: RequestInit): Promise<KnowledgeBridgeResult<T>> {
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

  listCollections(query?: Record<string, string | undefined>) {
    const params = new URLSearchParams();
    if (query) {
      for (const [k, v] of Object.entries(query)) {
        if (v) params.set(k, v);
      }
    }
    const q = params.toString() ? `?${params.toString()}` : "";
    return this.requestJson<{ collections: KnowledgeCollectionRecord[]; count: number }>(
      `/api/v1/knowledge/collections${q}`
    );
  }

  createCollection(payload: Record<string, unknown>) {
    return this.requestJson<KnowledgeCollectionRecord>("/api/v1/knowledge/collections", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getCollection(collectionId: string) {
    return this.requestJson<KnowledgeCollectionRecord>(
      `/api/v1/knowledge/collections/${encodeURIComponent(collectionId)}`
    );
  }

  updateCollection(collectionId: string, payload: Record<string, unknown>) {
    return this.requestJson<KnowledgeCollectionRecord>(
      `/api/v1/knowledge/collections/${encodeURIComponent(collectionId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  archiveCollection(collectionId: string) {
    return this.requestJson<KnowledgeCollectionRecord>(
      `/api/v1/knowledge/collections/${encodeURIComponent(collectionId)}/archive`,
      { method: "POST", body: "{}" }
    );
  }

  restoreCollection(collectionId: string) {
    return this.requestJson<KnowledgeCollectionRecord>(
      `/api/v1/knowledge/collections/${encodeURIComponent(collectionId)}/restore`,
      { method: "POST", body: "{}" }
    );
  }

  deleteCollection(collectionId: string, confirm: boolean) {
    return this.requestJson<KnowledgeCollectionRecord>(
      `/api/v1/knowledge/collections/${encodeURIComponent(collectionId)}/delete`,
      { method: "POST", body: JSON.stringify({ confirm }) }
    );
  }

  registerSource(collectionId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ source: KnowledgeSourceRecord; validation: Record<string, unknown> }>(
      `/api/v1/knowledge/collections/${encodeURIComponent(collectionId)}/sources/register`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  listSources(collectionId: string, status?: string) {
    const q = status ? `?status=${encodeURIComponent(status)}` : "";
    return this.requestJson<{ sources: KnowledgeSourceRecord[]; count: number }>(
      `/api/v1/knowledge/collections/${encodeURIComponent(collectionId)}/sources${q}`
    );
  }

  getSource(sourceId: string) {
    return this.requestJson<KnowledgeSourceRecord>(`/api/v1/knowledge/sources/${encodeURIComponent(sourceId)}`);
  }

  validateSource(sourceId: string, payload: Record<string, unknown>) {
    return this.requestJson<Record<string, unknown>>(
      `/api/v1/knowledge/sources/${encodeURIComponent(sourceId)}/validate`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  ingestSource(sourceId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ job: IngestionJobRecord; revision: KnowledgeRevisionRecord | null; source: KnowledgeSourceRecord }>(
      `/api/v1/knowledge/sources/${encodeURIComponent(sourceId)}/ingest`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  reingestSource(sourceId: string, payload: Record<string, unknown>) {
    return this.requestJson<Record<string, unknown>>(
      `/api/v1/knowledge/sources/${encodeURIComponent(sourceId)}/reingest`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  removeSource(sourceId: string) {
    return this.requestJson<KnowledgeSourceRecord>(
      `/api/v1/knowledge/sources/${encodeURIComponent(sourceId)}/remove`,
      { method: "POST", body: "{}" }
    );
  }

  listRevisions(sourceId: string) {
    return this.requestJson<{ revisions: KnowledgeRevisionRecord[]; count: number }>(
      `/api/v1/knowledge/sources/${encodeURIComponent(sourceId)}/revisions`
    );
  }

  getRevision(revisionId: string) {
    return this.requestJson<KnowledgeRevisionRecord>(
      `/api/v1/knowledge/revisions/${encodeURIComponent(revisionId)}`
    );
  }

  listSections(revisionId: string) {
    return this.requestJson<{ sections: KnowledgeSectionRecord[]; count: number }>(
      `/api/v1/knowledge/revisions/${encodeURIComponent(revisionId)}/sections`
    );
  }

  listTables(revisionId: string) {
    return this.requestJson<{ tables: KnowledgeTableRecord[]; count: number }>(
      `/api/v1/knowledge/revisions/${encodeURIComponent(revisionId)}/tables`
    );
  }

  listIngestionJobs(query?: Record<string, string | undefined>) {
    const params = new URLSearchParams();
    if (query) {
      for (const [k, v] of Object.entries(query)) {
        if (v) params.set(k, v);
      }
    }
    const q = params.toString() ? `?${params.toString()}` : "";
    return this.requestJson<{ jobs: IngestionJobRecord[]; count: number }>(
      `/api/v1/knowledge/ingestion/jobs${q}`
    );
  }

  getIngestionJob(jobId: string) {
    return this.requestJson<IngestionJobRecord>(`/api/v1/knowledge/ingestion/jobs/${encodeURIComponent(jobId)}`);
  }

  cancelIngestion(jobId: string) {
    return this.requestJson<IngestionJobRecord>(
      `/api/v1/knowledge/ingestion/jobs/${encodeURIComponent(jobId)}/cancel`,
      { method: "POST", body: "{}" }
    );
  }

  exportCollection(collectionId: string) {
    return this.requestJson<{ record: Record<string, unknown>; archive_base64: string; content_digest: string }>(
      `/api/v1/knowledge/collections/${encodeURIComponent(collectionId)}/export`,
      { method: "POST", body: "{}" }
    );
  }
}
