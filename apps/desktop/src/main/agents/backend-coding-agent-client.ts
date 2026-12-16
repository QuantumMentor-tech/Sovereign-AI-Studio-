import type {
  CodingAgentSettings,
  CodingAgentStatus,
  CodingTaskRecord,
} from "../../shared/coding-agent-contracts.js";
import type { CodingChangeItem } from "../../shared/coding-change-contracts.js";
import type { CodingPlanRecord } from "../../shared/coding-plan-contracts.js";
import type { CodingCompletionReport } from "../../shared/coding-review-contracts.js";
import type { CodingTestRunRecord } from "../../shared/coding-test-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface CodingAgentBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendCodingAgentClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<CodingAgentBridgeResult<T>> {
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

  getSettings(): Promise<CodingAgentBridgeResult<CodingAgentSettings>> {
    return this.requestJson("/api/v1/agents/coding/settings");
  }

  updateSettings(
    payload: Record<string, unknown>
  ): Promise<CodingAgentBridgeResult<CodingAgentSettings>> {
    return this.requestJson("/api/v1/agents/coding/settings", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  }

  getStatus(): Promise<CodingAgentBridgeResult<CodingAgentStatus>> {
    return this.requestJson("/api/v1/agents/coding/status");
  }

  enable(): Promise<CodingAgentBridgeResult<CodingAgentSettings>> {
    return this.requestJson("/api/v1/agents/coding/enable", { method: "POST" });
  }

  disable(): Promise<CodingAgentBridgeResult<CodingAgentSettings>> {
    return this.requestJson("/api/v1/agents/coding/disable", { method: "POST" });
  }

  createTask(
    payload: Record<string, unknown>
  ): Promise<CodingAgentBridgeResult<CodingTaskRecord>> {
    return this.requestJson("/api/v1/agents/coding/tasks", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  listTasks(
    projectId?: string
  ): Promise<CodingAgentBridgeResult<{ tasks: CodingTaskRecord[] }>> {
    const qs = projectId ? `?project_id=${encodeURIComponent(projectId)}` : "";
    return this.requestJson(`/api/v1/agents/coding/tasks${qs}`);
  }

  getTask(taskId: string): Promise<CodingAgentBridgeResult<CodingTaskRecord>> {
    return this.requestJson(`/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}`);
  }

  cancelTask(taskId: string): Promise<CodingAgentBridgeResult<CodingTaskRecord>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/cancel`,
      { method: "POST" }
    );
  }

  getBaseline(taskId: string): Promise<CodingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/baseline`
    );
  }

  getPlan(taskId: string): Promise<CodingAgentBridgeResult<CodingPlanRecord>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/plan`
    );
  }

  updatePlan(
    taskId: string,
    payload: Record<string, unknown>
  ): Promise<CodingAgentBridgeResult<CodingPlanRecord>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/plan`,
      { method: "PATCH", body: JSON.stringify(payload) }
    );
  }

  approvePlan(
    taskId: string,
    payload?: Record<string, unknown>
  ): Promise<CodingAgentBridgeResult<CodingPlanRecord>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/plan/approve`,
      { method: "POST", body: JSON.stringify(payload ?? {}) }
    );
  }

  rejectPlan(
    taskId: string,
    payload?: Record<string, unknown>
  ): Promise<CodingAgentBridgeResult<CodingPlanRecord>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/plan/reject`,
      { method: "POST", body: JSON.stringify(payload ?? {}) }
    );
  }

  listChanges(
    taskId: string
  ): Promise<CodingAgentBridgeResult<{ changes: CodingChangeItem[] }>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/changes`
    );
  }

  approveChange(
    taskId: string,
    changeId: string,
    payload?: Record<string, unknown>
  ): Promise<CodingAgentBridgeResult<CodingChangeItem>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/changes/${encodeURIComponent(changeId)}/approve`,
      { method: "POST", body: JSON.stringify(payload ?? {}) }
    );
  }

  rejectChange(
    taskId: string,
    changeId: string,
    payload?: Record<string, unknown>
  ): Promise<CodingAgentBridgeResult<CodingChangeItem>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/changes/${encodeURIComponent(changeId)}/reject`,
      { method: "POST", body: JSON.stringify(payload ?? {}) }
    );
  }

  listTests(
    taskId: string
  ): Promise<CodingAgentBridgeResult<{ test_plan: unknown; runs: CodingTestRunRecord[] }>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/tests`
    );
  }

  runTests(
    taskId: string,
    payload: Record<string, unknown>
  ): Promise<CodingAgentBridgeResult<CodingTestRunRecord>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/tests/run`,
      { method: "POST", body: JSON.stringify(payload) }
    );
  }

  getReview(taskId: string): Promise<CodingAgentBridgeResult<Record<string, unknown>>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/review`
    );
  }

  listGitProposals(
    taskId: string
  ): Promise<CodingAgentBridgeResult<{ git_proposals: Array<Record<string, unknown>> }>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/git-proposals`
    );
  }

  getCompletionReport(
    taskId: string
  ): Promise<CodingAgentBridgeResult<CodingCompletionReport>> {
    return this.requestJson(
      `/api/v1/agents/coding/tasks/${encodeURIComponent(taskId)}/completion-report`
    );
  }
}
