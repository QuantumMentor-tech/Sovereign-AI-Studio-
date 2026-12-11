/**
 * Typed IPC registration for Phase 8 Step 45: Planning and Task-Decomposition.
 */
import type { IpcMain } from 'electron';

import type { PlanStepUpdateRequest, PlanningStrategy } from '../../shared/plan-contracts.js';
import { PLANNING_IPC_CHANNELS } from '../../shared/planning-ipc-channels.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';
import { BackendPlanningClient } from './backend-planning-client.js';
import {
  validateDependencyAddRequest,
  validatePlanId,
  validateStepAddRequest,
} from './planning-validation.js';

export function registerPlanningIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendPlanningClient(getConfig);

  ipcMain.handle(
    PLANNING_IPC_CHANNELS.CREATE_PLAN,
    async (_evt, taskRequestId: unknown, strategy?: PlanningStrategy) => {
      try {
        return await client.createPlan(
          validatePlanId(taskRequestId, 'taskRequestId'),
          strategy ?? 'deterministic-template'
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid createPlan.' };
      }
    }
  );

  ipcMain.handle(PLANNING_IPC_CHANNELS.LIST_PLANS, async (_evt, taskRequestId: unknown) => {
    try {
      return await client.listPlans(validatePlanId(taskRequestId, 'taskRequestId'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid listPlans.' };
    }
  });

  ipcMain.handle(PLANNING_IPC_CHANNELS.GET_PLAN, async (_evt, planId: unknown) => {
    try {
      return await client.getPlan(validatePlanId(planId));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid planId.' };
    }
  });

  ipcMain.handle(PLANNING_IPC_CHANNELS.VALIDATE_PLAN, async (_evt, planId: unknown) => {
    try {
      return await client.validatePlan(validatePlanId(planId));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid planId.' };
    }
  });

  ipcMain.handle(PLANNING_IPC_CHANNELS.SIMULATE_PLAN, async (_evt, planId: unknown) => {
    try {
      return await client.simulatePlan(validatePlanId(planId));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid planId.' };
    }
  });

  ipcMain.handle(
    PLANNING_IPC_CHANNELS.APPROVE_PLAN,
    async (_evt, planId: unknown, expectedRevision: unknown) => {
      try {
        if (typeof expectedRevision !== 'number' || !Number.isInteger(expectedRevision) || expectedRevision < 1) {
          throw new Error('expectedRevision must be a positive integer.');
        }
        return await client.approvePlan(validatePlanId(planId), expectedRevision);
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid approvePlan.' };
      }
    }
  );

  ipcMain.handle(
    PLANNING_IPC_CHANNELS.REJECT_PLAN,
    async (_evt, planId: unknown, expectedRevision: unknown) => {
      try {
        if (typeof expectedRevision !== 'number' || !Number.isInteger(expectedRevision) || expectedRevision < 1) {
          throw new Error('expectedRevision must be a positive integer.');
        }
        return await client.rejectPlan(validatePlanId(planId), expectedRevision);
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid rejectPlan.' };
      }
    }
  );

  ipcMain.handle(PLANNING_IPC_CHANNELS.REVISE_PLAN, async (_evt, planId: unknown) => {
    try {
      return await client.revisePlan(validatePlanId(planId));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid planId.' };
    }
  });

  ipcMain.handle(
    PLANNING_IPC_CHANNELS.ADD_STEP,
    async (_evt, planId: unknown, rawBody: unknown) => {
      try {
        return await client.addStep(validatePlanId(planId), validateStepAddRequest(rawBody));
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid addStep.' };
      }
    }
  );

  ipcMain.handle(
    PLANNING_IPC_CHANNELS.UPDATE_STEP,
    async (_evt, planId: unknown, stepId: unknown, body: PlanStepUpdateRequest) => {
      try {
        return await client.updateStep(
          validatePlanId(planId),
          validatePlanId(stepId, 'stepId'),
          body
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid updateStep.' };
      }
    }
  );

  ipcMain.handle(
    PLANNING_IPC_CHANNELS.REMOVE_STEP,
    async (_evt, planId: unknown, stepId: unknown) => {
      try {
        return await client.removeStep(
          validatePlanId(planId),
          validatePlanId(stepId, 'stepId')
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid removeStep.' };
      }
    }
  );

  ipcMain.handle(
    PLANNING_IPC_CHANNELS.ADD_DEPENDENCY,
    async (_evt, planId: unknown, rawBody: unknown) => {
      try {
        return await client.addDependency(
          validatePlanId(planId),
          validateDependencyAddRequest(rawBody)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid addDependency.' };
      }
    }
  );

  ipcMain.handle(
    PLANNING_IPC_CHANNELS.REMOVE_DEPENDENCY,
    async (_evt, planId: unknown, dependencyId: unknown) => {
      try {
        return await client.removeDependency(
          validatePlanId(planId),
          validatePlanId(dependencyId, 'dependencyId')
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid removeDependency.' };
      }
    }
  );
}
