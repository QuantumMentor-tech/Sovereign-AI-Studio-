/**
 * Job IPC registration — Step 22.
 * Exactly four new channels. Sender validation on all.
 * Client request IDs generated in main. Renderer cannot supply them.
 */
import * as crypto from 'node:crypto';
import { ipcMain } from 'electron';
import type { IpcMainInvokeEvent } from 'electron';
import { TaskIpcChannels } from '../../shared/task-ipc-channels.js';
import { isSenderApproved } from '../security-policy.js';
import { BackendJobClient } from './backend-job-client.js';
import {
  validateSubmitRequest,
  validateJobId,
  validateListQuery,
} from './job-payload-validation.js';
import type { BackendLifecycleManager } from '../backend/backend-lifecycle-manager.js';

export function registerJobIpc(manager: BackendLifecycleManager): () => void {
  // ── tasks:get-catalog ────────────────────────────────────────────────────
  ipcMain.removeHandler(TaskIpcChannels.GET_CATALOG);
  ipcMain.handle(TaskIpcChannels.GET_CATALOG, async (event: IpcMainInvokeEvent, ...args) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (args.length > 0) throw new Error('Unexpected arguments');
    return manager.withReadyBackendClient(async (client) => {
      const jobClient = BackendJobClient.fromBackendClient(client);
      return jobClient.getTaskCatalog();
    });
  });

  // ── jobs:submit ──────────────────────────────────────────────────────────
  ipcMain.removeHandler(TaskIpcChannels.SUBMIT_JOB);
  ipcMain.handle(TaskIpcChannels.SUBMIT_JOB, async (event: IpcMainInvokeEvent, raw: unknown, ...rest) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (rest.length > 0) throw new Error('Unexpected arguments');
    const validated = validateSubmitRequest(raw);
    // Generate client_request_id in main — renderer cannot provide it
    const clientRequestId = crypto.randomUUID();
    return manager.withReadyBackendClient(async (client) => {
      const jobClient = BackendJobClient.fromBackendClient(client);
      return jobClient.submitJob({ ...validated, client_request_id: clientRequestId });
    });
  });

  // ── jobs:get ─────────────────────────────────────────────────────────────
  ipcMain.removeHandler(TaskIpcChannels.GET_JOB);
  ipcMain.handle(TaskIpcChannels.GET_JOB, async (event: IpcMainInvokeEvent, raw: unknown, ...rest) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (rest.length > 0) throw new Error('Unexpected arguments');
    const jobId = validateJobId(raw);
    return manager.withReadyBackendClient(async (client) => {
      const jobClient = BackendJobClient.fromBackendClient(client);
      return jobClient.getJob(jobId);
    });
  });

  // ── jobs:list ────────────────────────────────────────────────────────────
  ipcMain.removeHandler(TaskIpcChannels.LIST_JOBS);
  ipcMain.handle(TaskIpcChannels.LIST_JOBS, async (event: IpcMainInvokeEvent, raw: unknown, ...rest) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (rest.length > 0) throw new Error('Unexpected arguments');
    const query = validateListQuery(raw);
    return manager.withReadyBackendClient(async (client) => {
      const jobClient = BackendJobClient.fromBackendClient(client);
      return jobClient.listJobs(query);
    });
  });

  return function cleanup() {
    ipcMain.removeHandler(TaskIpcChannels.GET_CATALOG);
    ipcMain.removeHandler(TaskIpcChannels.SUBMIT_JOB);
    ipcMain.removeHandler(TaskIpcChannels.GET_JOB);
    ipcMain.removeHandler(TaskIpcChannels.LIST_JOBS);
  };
}
