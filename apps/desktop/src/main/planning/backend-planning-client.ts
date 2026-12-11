/**
 * Electron-main HTTP client for Phase 8 Step 45 Planning APIs.
 */
import type {
  ExecutionPlanRecord,
  PlanDependencyAddRequest,
  PlanStepAddRequest,
  PlanStepUpdateRequest,
  PlanningStrategy,
} from '../../shared/plan-contracts.js';
import type {
  PlanSimulationReport,
  ValidationResultStatus,
} from '../../shared/plan-validation-contracts.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';

export interface PlanningBridgeResult<T> {
  ok: boolean;
  data?: T;
  error?: string;
}

export class BackendPlanningClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  private async requestJson<T>(path: string, init?: RequestInit): Promise<PlanningBridgeResult<T>> {
    const cfg = this.getConfig();
    if (!cfg) return { ok: false, error: 'Backend is not ready.' };
    try {
      const res = await fetch(`http://127.0.0.1:${cfg.port}${path}`, {
        ...init,
        headers: {
          Authorization: `Bearer ${cfg.token}`,
          ...(init?.body ? { 'Content-Type': 'application/json' } : {}),
          ...(init?.headers ?? {}),
        },
      });
      if (!res.ok) {
        const text = await res.text().catch(() => '');
        return { ok: false, error: text || `Request failed (${res.status})` };
      }
      return { ok: true, data: (await res.json()) as T };
    } catch (err) {
      return {
        ok: false,
        error: err instanceof Error ? err.message : 'Planning request failed.',
      };
    }
  }

  createPlan(taskRequestId: string, strategy: PlanningStrategy = 'deterministic-template') {
    return this.requestJson<{ plan: ExecutionPlanRecord }>(
      `/api/v1/task-requests/${encodeURIComponent(taskRequestId)}/plans`,
      { method: 'POST', body: JSON.stringify({ strategy }) }
    );
  }

  listPlans(taskRequestId: string) {
    return this.requestJson<{ items: ExecutionPlanRecord[] }>(
      `/api/v1/task-requests/${encodeURIComponent(taskRequestId)}/plans`
    );
  }

  getPlan(planId: string) {
    return this.requestJson<{ plan: ExecutionPlanRecord }>(
      `/api/v1/plans/${encodeURIComponent(planId)}`
    );
  }

  validatePlan(planId: string) {
    return this.requestJson<{ plan: ExecutionPlanRecord; validation_result: ValidationResultStatus }>(
      `/api/v1/plans/${encodeURIComponent(planId)}/validate`,
      { method: 'POST' }
    );
  }

  simulatePlan(planId: string) {
    return this.requestJson<{ simulation: PlanSimulationReport }>(
      `/api/v1/plans/${encodeURIComponent(planId)}/simulate`,
      { method: 'POST' }
    );
  }

  approvePlan(planId: string, expectedRevision: number) {
    return this.requestJson<{ plan: ExecutionPlanRecord }>(
      `/api/v1/plans/${encodeURIComponent(planId)}/approve`,
      { method: 'POST', body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  rejectPlan(planId: string, expectedRevision: number) {
    return this.requestJson<{ plan: ExecutionPlanRecord }>(
      `/api/v1/plans/${encodeURIComponent(planId)}/reject`,
      { method: 'POST', body: JSON.stringify({ expected_revision: expectedRevision }) }
    );
  }

  revisePlan(planId: string) {
    return this.requestJson<{ plan: ExecutionPlanRecord }>(
      `/api/v1/plans/${encodeURIComponent(planId)}/revise`,
      { method: 'POST' }
    );
  }

  addStep(planId: string, body: PlanStepAddRequest) {
    return this.requestJson<{ plan: ExecutionPlanRecord }>(
      `/api/v1/plans/${encodeURIComponent(planId)}/steps`,
      { method: 'POST', body: JSON.stringify(body) }
    );
  }

  updateStep(planId: string, stepId: string, body: PlanStepUpdateRequest) {
    return this.requestJson<{ plan: ExecutionPlanRecord }>(
      `/api/v1/plans/${encodeURIComponent(planId)}/steps/${encodeURIComponent(stepId)}`,
      { method: 'PATCH', body: JSON.stringify(body) }
    );
  }

  removeStep(planId: string, stepId: string) {
    return this.requestJson<{ plan: ExecutionPlanRecord }>(
      `/api/v1/plans/${encodeURIComponent(planId)}/steps/${encodeURIComponent(stepId)}/remove`,
      { method: 'POST' }
    );
  }

  addDependency(planId: string, body: PlanDependencyAddRequest) {
    return this.requestJson<{ plan: ExecutionPlanRecord }>(
      `/api/v1/plans/${encodeURIComponent(planId)}/dependencies`,
      { method: 'POST', body: JSON.stringify(body) }
    );
  }

  removeDependency(planId: string, dependencyId: string) {
    return this.requestJson<{ plan: ExecutionPlanRecord }>(
      `/api/v1/plans/${encodeURIComponent(planId)}/dependencies/${encodeURIComponent(dependencyId)}`,
      { method: 'DELETE' }
    );
  }
}
