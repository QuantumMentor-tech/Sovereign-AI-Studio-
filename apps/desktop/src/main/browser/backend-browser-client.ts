import type {
  BrowserSessionRecord,
  UrlInspectionResult,
} from "../../shared/browser-contracts.js";
import type { ResearchCitationRecord } from "../../shared/citation-contracts.js";
import type {
  ResearchEvidenceRecord,
  SourceComparisonRecord,
} from "../../shared/evidence-contracts.js";
import type {
  CreateSourceSetRequest,
  ResearchSourceRecord,
  SourceSetRecord,
} from "../../shared/research-source-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface BrowserResearchBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendBrowserResearchClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<BrowserResearchBridgeResult<T>> {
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

  inspectUrl(url: string) {
    return this.requestJson<UrlInspectionResult>("/api/v1/browser/inspect-url", {
      method: "POST",
      body: JSON.stringify({ url }),
    });
  }

  listSessions(state?: string) {
    const qs = state ? `?state=${encodeURIComponent(state)}` : "";
    return this.requestJson<{ sessions: BrowserSessionRecord[] }>(`/api/v1/browser/sessions${qs}`);
  }

  getSession(sessionId: string) {
    return this.requestJson<{ session: BrowserSessionRecord }>(
      `/api/v1/browser/sessions/${encodeURIComponent(sessionId)}`
    );
  }

  cancelSession(sessionId: string) {
    return this.requestJson<{ session: BrowserSessionRecord }>(
      `/api/v1/browser/sessions/${encodeURIComponent(sessionId)}/cancel`,
      { method: "POST" }
    );
  }

  createSourceSet(request: CreateSourceSetRequest) {
    return this.requestJson<{ source_set: SourceSetRecord }>("/api/v1/research/source-sets", {
      method: "POST",
      body: JSON.stringify(request),
    });
  }

  listSourceSets(projectId?: string) {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson<{ source_sets: SourceSetRecord[] }>(`/api/v1/research/source-sets${qs}`);
  }

  getSourceSet(sourceSetId: string) {
    return this.requestJson<{ source_set: SourceSetRecord }>(
      `/api/v1/research/source-sets/${encodeURIComponent(sourceSetId)}`
    );
  }

  archiveSourceSet(sourceSetId: string, expectedRevision: number) {
    return this.requestJson<{ source_set: SourceSetRecord }>(
      `/api/v1/research/source-sets/${encodeURIComponent(sourceSetId)}/archive`,
      { method: "POST", body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  listSources(sourceSetId: string) {
    return this.requestJson<{ sources: ResearchSourceRecord[] }>(
      `/api/v1/research/source-sets/${encodeURIComponent(sourceSetId)}/sources`
    );
  }

  getSource(sourceId: string) {
    return this.requestJson<{ source: ResearchSourceRecord }>(
      `/api/v1/research/sources/${encodeURIComponent(sourceId)}`
    );
  }

  listEvidence(sourceId: string) {
    return this.requestJson<{ evidence: ResearchEvidenceRecord[] }>(
      `/api/v1/research/sources/${encodeURIComponent(sourceId)}/evidence`
    );
  }

  listCitations(sourceSetId: string) {
    return this.requestJson<{ citations: ResearchCitationRecord[] }>(
      `/api/v1/research/source-sets/${encodeURIComponent(sourceSetId)}/citations`
    );
  }

  getComparison(sourceSetId: string) {
    return this.requestJson<{ comparison: SourceComparisonRecord | null }>(
      `/api/v1/research/source-sets/${encodeURIComponent(sourceSetId)}/comparison`
    );
  }
}
