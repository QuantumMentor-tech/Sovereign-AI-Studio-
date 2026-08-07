/**
 * Job IPC registration — Step 23 (updated from Step 22).
 * Six channels: 4 from Step 22 + cancel + event stream.
 * Sender validation on all handlers.
 * Client request IDs generated in main. Renderer cannot supply them.
 */
import * as crypto from 'node:crypto';
import { ipcMain } from 'electron';
import type { IpcMainInvokeEvent, WebContents } from 'electron';
import { TaskIpcChannels } from '../../shared/task-ipc-channels.js';
import { isSenderApproved } from '../security-policy.js';
import { BackendJobClient } from './backend-job-client.js';
import { BackendJobEventStream } from './backend-job-event-stream.js';
import {
  validateSubmitRequest,
  validateJobId,
  validateListQuery,
} from './job-payload-validation.js';
import { isValidJobIdForCancel } from '../../shared/job-event-protocol.js';
import type { BackendLifecycleManager } from '../backend/backend-lifecycle-manager.js';
import type { JobEventEnvelope } from '../../shared/job-event-contracts.js';

// One stream instance — rebuilt on each new backend connection
let _activeStream: BackendJobEventStream | null = null;

function disposeStream(): void {
  _activeStream?.dispose();
  _activeStream = null;
}

function ensureStream(client: BackendJobClient, windows: () => WebContents[]): void {
  if (_activeStream !== null) return;

  const stream = client.createEventStream(Date.now());
  _activeStream = stream;

  stream.on('event', (envelope: JobEventEnvelope) => {
    for (const wc of windows()) {
      if (!wc.isDestroyed()) {
        wc.send(TaskIpcChannels.JOB_EVENT, envelope);
      }
    }
  });

  stream.on('reset', () => {
    const resetEvent: JobEventEnvelope = {
      event_id: 0,
      event_type: 'stream.reset',
      backend_session_id: '',
      job_id: null,
      job_revision: null,
      occurred_at: new Date().toISOString(),
      payload: { reason: 'stream_reset' },
    };
    for (const wc of windows()) {
      if (!wc.isDestroyed()) {
        wc.send(TaskIpcChannels.JOB_EVENT, resetEvent);
      }
    }
    // Stream reset means backend restarted — destroy and let next request recreate
    disposeStream();
  });

  stream.start();
}

export function registerJobIpc(
  manager: BackendLifecycleManager,
  getWindows?: () => WebContents[],
): () => void {
  const windows = getWindows ?? (() => []);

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
    const clientRequestId = crypto.randomUUID();
    return manager.withReadyBackendClient(async (client) => {
      const jobClient = BackendJobClient.fromBackendClient(client);
      ensureStream(jobClient, windows);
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

  // ── jobs:cancel ──────────────────────────────────────────────────────────
  ipcMain.removeHandler(TaskIpcChannels.CANCEL_JOB);
  ipcMain.handle(TaskIpcChannels.CANCEL_JOB, async (event: IpcMainInvokeEvent, raw: unknown, ...rest) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (rest.length > 0) throw new Error('Unexpected arguments');
    if (!isValidJobIdForCancel(raw)) throw new Error('Invalid job ID for cancellation');
    const jobId = raw as string;
    return manager.withReadyBackendClient(async (client) => {
      const jobClient = BackendJobClient.fromBackendClient(client);
      return jobClient.cancelJob(jobId);
    });
  });

  return function cleanup() {
    ipcMain.removeHandler(TaskIpcChannels.GET_CATALOG);
    ipcMain.removeHandler(TaskIpcChannels.SUBMIT_JOB);
    ipcMain.removeHandler(TaskIpcChannels.GET_JOB);
    ipcMain.removeHandler(TaskIpcChannels.LIST_JOBS);
    ipcMain.removeHandler(TaskIpcChannels.CANCEL_JOB);
    disposeStream();
  };
}
