/**
 * Typed IPC registration for Phase 8 Step 44: Intent Classification & Task Routing.
 */
import type { IpcMain } from 'electron';

import { TASK_ROUTING_IPC_CHANNELS } from '../../shared/task-routing-ipc-channels.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';
import { BackendTaskRoutingClient } from './backend-task-routing-client.js';
import {
  validateIdArg,
  validateRevisionArg,
  validateTaskRequestCreateInput,
} from './task-routing-validation.js';

export function registerTaskRoutingIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendTaskRoutingClient(getConfig);

  ipcMain.handle(TASK_ROUTING_IPC_CHANNELS.CREATE_TASK_REQUEST, async (_evt, rawInput: unknown) => {
    try {
      const input = validateTaskRequestCreateInput(rawInput);
      return await client.createTaskRequest(input);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid task request.' };
    }
  });

  ipcMain.handle(
    TASK_ROUTING_IPC_CHANNELS.LIST_TASK_REQUESTS,
    async (_evt, query?: { project_id?: string; status?: string; limit?: number }) =>
      client.listTaskRequests(query)
  );

  ipcMain.handle(TASK_ROUTING_IPC_CHANNELS.GET_TASK_REQUEST, async (_evt, id: unknown) => {
    try {
      return await client.getTaskRequest(validateIdArg(id, 'task_request_id'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid task_request_id.' };
    }
  });

  ipcMain.handle(TASK_ROUTING_IPC_CHANNELS.CLASSIFY_TASK, async (_evt, id: unknown) => {
    try {
      return await client.classifyTask(validateIdArg(id, 'task_request_id'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid task_request_id.' };
    }
  });

  ipcMain.handle(TASK_ROUTING_IPC_CHANNELS.ROUTE_TASK, async (_evt, id: unknown) => {
    try {
      return await client.routeTask(validateIdArg(id, 'task_request_id'));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : 'Invalid task_request_id.' };
    }
  });

  ipcMain.handle(TASK_ROUTING_IPC_CHANNELS.GET_DECISION, async (_evt, id: unknown) => {
    try {
      return await client.getDecision(validateIdArg(id, 'routing_decision_id'));
    } catch (err) {
      return {
        ok: false,
        error: err instanceof Error ? err.message : 'Invalid routing_decision_id.',
      };
    }
  });

  ipcMain.handle(
    TASK_ROUTING_IPC_CHANNELS.APPROVE_DECISION,
    async (_evt, id: unknown, expectedRevision: unknown) => {
      try {
        return await client.approveDecision(
          validateIdArg(id, 'routing_decision_id'),
          validateRevisionArg(expectedRevision)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid approve request.' };
      }
    }
  );

  ipcMain.handle(
    TASK_ROUTING_IPC_CHANNELS.REJECT_DECISION,
    async (_evt, id: unknown, expectedRevision: unknown) => {
      try {
        return await client.rejectDecision(
          validateIdArg(id, 'routing_decision_id'),
          validateRevisionArg(expectedRevision)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : 'Invalid reject request.' };
      }
    }
  );

  ipcMain.handle(TASK_ROUTING_IPC_CHANNELS.REFRESH_DECISION, async (_evt, id: unknown) => {
    try {
      return await client.refreshDecision(validateIdArg(id, 'routing_decision_id'));
    } catch (err) {
      return {
        ok: false,
        error: err instanceof Error ? err.message : 'Invalid routing_decision_id.',
      };
    }
  });
}
