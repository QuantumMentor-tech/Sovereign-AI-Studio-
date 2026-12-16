import type { EmbeddingModelRecord, EmbeddingProfileRecord } from "../../shared/embedding-contracts.js";
import type { CollectionIndexStateRecord, RetrievalIndexJobRecord } from "../../shared/indexing-contracts.js";
import type { RetrievalBenchmarkRecord } from "../../shared/retrieval-benchmark-contracts.js";
import type { ChunkingProfileRecord, HybridSearchProfileRecord } from "../../shared/retrieval-contracts.js";
import type { SearchResponsePayload } from "../../shared/search-result-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface RetrievalBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendRetrievalClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(path: string, init?: RequestInit): Promise<RetrievalBridgeResult<T>> {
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

  listChunkingProfiles() {
    return this.requestJson<{ profiles: ChunkingProfileRecord[]; count: number }>("/api/v1/retrieval/chunking-profiles");
  }

  listEmbeddingModels() {
    return this.requestJson<{ models: EmbeddingModelRecord[]; count: number }>("/api/v1/retrieval/embedding-models");
  }

  validateEmbeddingModel(modelId: string) {
    return this.requestJson<{ model: EmbeddingModelRecord; validation: Record<string, unknown> }>(
      `/api/v1/retrieval/embedding-models/${encodeURIComponent(modelId)}/validate`,
      { method: "POST", body: "{}" }
    );
  }

  listEmbeddingProfiles() {
    return this.requestJson<{ profiles: EmbeddingProfileRecord[]; count: number }>("/api/v1/retrieval/embedding-profiles");
  }

  createEmbeddingProfile(payload: Record<string, unknown>) {
    return this.requestJson<EmbeddingProfileRecord>("/api/v1/retrieval/embedding-profiles", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  updateEmbeddingProfile(profileId: string, payload: Record<string, unknown>) {
    return this.requestJson<EmbeddingProfileRecord>(
      `/api/v1/retrieval/embedding-profiles/${encodeURIComponent(profileId)}`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  getCollectionIndexState(collectionId: string) {
    return this.requestJson<CollectionIndexStateRecord>(
      `/api/v1/retrieval/collections/${encodeURIComponent(collectionId)}/index-state`
    );
  }

  indexCollection(collectionId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ job: RetrievalIndexJobRecord; index_state: CollectionIndexStateRecord }>(
      `/api/v1/retrieval/collections/${encodeURIComponent(collectionId)}/index`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  rebuildCollection(collectionId: string, payload: Record<string, unknown>) {
    return this.requestJson<{ job: RetrievalIndexJobRecord; index_state: CollectionIndexStateRecord }>(
      `/api/v1/retrieval/collections/${encodeURIComponent(collectionId)}/rebuild`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  listIndexJobs(collectionId?: string) {
    const q = collectionId ? `?collection_id=${encodeURIComponent(collectionId)}` : "";
    return this.requestJson<{ jobs: RetrievalIndexJobRecord[]; count: number }>(`/api/v1/retrieval/index-jobs${q}`);
  }

  getIndexJob(jobId: string) {
    return this.requestJson<RetrievalIndexJobRecord>(`/api/v1/retrieval/index-jobs/${encodeURIComponent(jobId)}`);
  }

  cancelIndexJob(jobId: string) {
    return this.requestJson<RetrievalIndexJobRecord>(
      `/api/v1/retrieval/index-jobs/${encodeURIComponent(jobId)}/cancel`,
      { method: "POST", body: "{}" }
    );
  }

  search(payload: Record<string, unknown>) {
    return this.requestJson<SearchResponsePayload>("/api/v1/retrieval/search", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listHybridProfiles() {
    return this.requestJson<{ profiles: HybridSearchProfileRecord[]; count: number }>("/api/v1/retrieval/hybrid-profiles");
  }

  listBenchmarks(collectionId?: string) {
    const q = collectionId ? `?collection_id=${encodeURIComponent(collectionId)}` : "";
    return this.requestJson<{ benchmarks: RetrievalBenchmarkRecord[]; count: number }>(`/api/v1/retrieval/benchmarks${q}`);
  }

  runBenchmark(payload: Record<string, unknown>) {
    return this.requestJson<RetrievalBenchmarkRecord>("/api/v1/retrieval/benchmarks", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  getBenchmark(benchmarkId: string) {
    return this.requestJson<RetrievalBenchmarkRecord>(`/api/v1/retrieval/benchmarks/${encodeURIComponent(benchmarkId)}`);
  }
}
