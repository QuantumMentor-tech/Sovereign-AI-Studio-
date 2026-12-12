import type {
  ExecutionAttemptRecord,
  ExecutionDetailResponse,
  ExecutionRunRecord,
  ExecutionRunStepRecord,
  ExecutionStepOutputRecord,
  StartExecutionRequest,
} from "../../shared/execution-contracts.js";
import type { ExecutionRecoveryOptions } from "../../shared/recovery-contracts.js";
import type { ExecutionRollbackRecord, RollbackRequest } from "../../shared/rollback-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";

export interface ExecutionBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendExecutionClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(
    path: string,
    init?: RequestInit
  ): Promise<ExecutionBridgeResult<T>> {
    const cfg = this.getConfig();
    if (!cfg) {
      return { ok: false, error: "Backend is not ready." };
    }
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
        `Execution request failed with status ${resp.status}`;
      return { ok: false, error: msg };
    }
    return { ok: true, data: body as T };
  }

  async startExecution(
    request: StartExecutionRequest
  ): Promise<ExecutionBridgeResult<{ execution_run: ExecutionRunRecord; steps: ExecutionRunStepRecord[] }>> {
    return this.requestJson(`/api/v1/plans/${encodeURIComponent(request.plan_id)}/executions`, {
      method: "POST",
      body: JSON.stringify({
        step_bindings: request.step_bindings,
        requested_by: request.requested_by ?? "user",
        dry_run: request.dry_run ?? false,
      }),
    });
  }

  async listExecutions(
    planId?: string
  ): Promise<ExecutionBridgeResult<{ executions: ExecutionRunRecord[] }>> {
    const query = planId ? `?plan_id=${encodeURIComponent(planId)}` : "";
    return this.requestJson(`/api/v1/executions${query}`);
  }

  async getExecution(
    executionRunId: string
  ): Promise<ExecutionBridgeResult<ExecutionDetailResponse>> {
    return this.requestJson(`/api/v1/executions/${encodeURIComponent(executionRunId)}`);
  }

  async listSteps(
    executionRunId: string
  ): Promise<ExecutionBridgeResult<{ steps: ExecutionRunStepRecord[]; attempts: ExecutionAttemptRecord[] }>> {
    return this.requestJson(`/api/v1/executions/${encodeURIComponent(executionRunId)}/steps`);
  }

  async listOutputs(
    executionRunId: string
  ): Promise<ExecutionBridgeResult<{ outputs: ExecutionStepOutputRecord[] }>> {
    return this.requestJson(`/api/v1/executions/${encodeURIComponent(executionRunId)}/outputs`);
  }

  async cancelExecution(
    executionRunId: string
  ): Promise<ExecutionBridgeResult<{ execution_run: ExecutionRunRecord }>> {
    return this.requestJson(`/api/v1/executions/${encodeURIComponent(executionRunId)}/cancel`, {
      method: "POST",
    });
  }

  async resumeExecution(
    executionRunId: string
  ): Promise<ExecutionBridgeResult<{ execution_run: ExecutionRunRecord; steps: ExecutionRunStepRecord[] }>> {
    return this.requestJson(`/api/v1/executions/${encodeURIComponent(executionRunId)}/resume`, {
      method: "POST",
    });
  }

  async terminateExecution(
    executionRunId: string
  ): Promise<ExecutionBridgeResult<{ execution_run: ExecutionRunRecord }>> {
    return this.requestJson(`/api/v1/executions/${encodeURIComponent(executionRunId)}/terminate`, {
      method: "POST",
    });
  }

  async rollbackExecution(
    req: RollbackRequest
  ): Promise<ExecutionBridgeResult<{ rollback: ExecutionRollbackRecord; execution_run: ExecutionRunRecord | null }>> {
    return this.requestJson(`/api/v1/executions/${encodeURIComponent(req.execution_run_id)}/rollback`, {
      method: "POST",
      body: JSON.stringify({
        scope: req.scope,
        target_step_id: req.target_step_id ?? null,
        reason: req.reason ?? "user_requested",
      }),
    });
  }

  async getRecoveryOptions(
    executionRunId: string
  ): Promise<ExecutionBridgeResult<{ recovery_options: ExecutionRecoveryOptions }>> {
    return this.requestJson(`/api/v1/executions/${encodeURIComponent(executionRunId)}/recovery-options`);
  }

  async decideCheckpoint(
    checkpointId: string,
    action: "approve" | "reject" | "request-revision",
    note?: string
  ): Promise<ExecutionBridgeResult<{ execution_run: ExecutionRunRecord }>> {
    return this.requestJson(
      `/api/v1/execution-checkpoints/${encodeURIComponent(checkpointId)}/${action}`,
      {
        method: "POST",
        body: JSON.stringify({
          decided_by: "user",
          note: note ?? null,
        }),
      }
    );
  }
}
