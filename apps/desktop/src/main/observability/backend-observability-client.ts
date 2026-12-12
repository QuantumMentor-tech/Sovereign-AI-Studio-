import type { DecisionTraceRecord } from "../../shared/decision-trace-contracts.js";
import type {
  DiagnosticExportRecord,
  DiagnosticExportRequest,
  PerformanceSummaryResponse,
  RetentionPolicyRecord,
  RetentionRunRecord,
  SecurityAuditEventRecord,
  UpdateRetentionPolicyRequest,
} from "../../shared/observability-contracts.js";
import type { TaskHistoryItem, TaskHistoryQuery } from "../../shared/task-history-contracts.js";
import type {
  ObservabilityEventRecord,
  StateTransitionRecord,
  TraceSpanRecord,
} from "../../shared/trace-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface ObservabilityBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendObservabilityClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<ObservabilityBridgeResult<T>> {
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
      const detail = body.detail as Record<string, unknown> | undefined;
      const msg =
        (detail && typeof detail.message === "string" ? detail.message : null) ??
        `Observability request failed with status ${resp.status}`;
      return { ok: false, error: msg };
    }
    return { ok: true, data: body as T };
  }

  async listTaskHistory(
    query: TaskHistoryQuery = {}
  ): Promise<ObservabilityBridgeResult<{ items: TaskHistoryItem[] }>> {
    const params = new URLSearchParams();
    if (query.project_id) params.set("project_id", query.project_id);
    if (query.workspace_id) params.set("workspace_id", query.workspace_id);
    if (query.status) params.set("status", query.status);
    if (query.intent) params.set("intent", query.intent);
    if (query.route_type) params.set("route_type", query.route_type);
    if (query.limit !== undefined) params.set("limit", String(query.limit));
    if (query.offset !== undefined) params.set("offset", String(query.offset));
    const qs = params.toString();
    return this.requestJson(`/api/v1/task-history${qs ? `?${qs}` : ""}`);
  }

  async getTaskHistory(
    taskRequestId: string
  ): Promise<ObservabilityBridgeResult<{ task_history: TaskHistoryItem }>> {
    return this.requestJson(`/api/v1/task-history/${encodeURIComponent(taskRequestId)}`);
  }

  async getTrace(traceId: string): Promise<ObservabilityBridgeResult<{ trace: TaskHistoryItem }>> {
    return this.requestJson(`/api/v1/traces/${encodeURIComponent(traceId)}`);
  }

  async listEvents(
    traceId: string,
    limit?: number
  ): Promise<ObservabilityBridgeResult<{ events: ObservabilityEventRecord[] }>> {
    const qs = limit !== undefined ? `?limit=${limit}` : "";
    return this.requestJson(`/api/v1/traces/${encodeURIComponent(traceId)}/events${qs}`);
  }

  async listSpans(
    traceId: string
  ): Promise<ObservabilityBridgeResult<{ spans: TraceSpanRecord[] }>> {
    return this.requestJson(`/api/v1/traces/${encodeURIComponent(traceId)}/spans`);
  }

  async listDecisions(
    traceId: string
  ): Promise<ObservabilityBridgeResult<{ decisions: DecisionTraceRecord[] }>> {
    return this.requestJson(`/api/v1/traces/${encodeURIComponent(traceId)}/decisions`);
  }

  async listTransitions(
    traceId: string
  ): Promise<ObservabilityBridgeResult<{ transitions: StateTransitionRecord[] }>> {
    return this.requestJson(`/api/v1/traces/${encodeURIComponent(traceId)}/transitions`);
  }

  async getPerformanceSummary(
    metricName?: string
  ): Promise<ObservabilityBridgeResult<PerformanceSummaryResponse>> {
    const qs = metricName ? `?metric_name=${encodeURIComponent(metricName)}` : "";
    return this.requestJson(`/api/v1/observability/performance-summary${qs}`);
  }

  async listAuditEvents(
    limit?: number
  ): Promise<ObservabilityBridgeResult<{ audit_events: SecurityAuditEventRecord[] }>> {
    const qs = limit !== undefined ? `?limit=${limit}` : "";
    return this.requestJson(`/api/v1/observability/audit-events${qs}`);
  }

  async getRetentionPolicy(): Promise<ObservabilityBridgeResult<{ retention_policy: RetentionPolicyRecord }>> {
    return this.requestJson(`/api/v1/observability/retention-policy`);
  }

  async updateRetentionPolicy(
    req: UpdateRetentionPolicyRequest
  ): Promise<ObservabilityBridgeResult<{ retention_policy: RetentionPolicyRecord }>> {
    return this.requestJson(`/api/v1/observability/retention-policy`, {
      method: "PUT",
      body: JSON.stringify(req),
    });
  }

  async runRetention(): Promise<ObservabilityBridgeResult<{ retention_run: RetentionRunRecord }>> {
    return this.requestJson(`/api/v1/observability/retention/run`, { method: "POST" });
  }

  async exportDiagnostics(
    req: DiagnosticExportRequest = {}
  ): Promise<ObservabilityBridgeResult<{ export: DiagnosticExportRecord; archive_base64: string }>> {
    return this.requestJson(`/api/v1/observability/diagnostics/export`, {
      method: "POST",
      body: JSON.stringify({ limit: req.limit ?? 50 }),
    });
  }

  async listDiagnosticExports(): Promise<
    ObservabilityBridgeResult<{ exports: DiagnosticExportRecord[] }>
  > {
    return this.requestJson(`/api/v1/observability/diagnostics/exports`);
  }
}
