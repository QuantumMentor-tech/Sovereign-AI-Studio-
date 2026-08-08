/**
 * Project and workspace IPC registration — Step 27.
 * 14 channels. Strict validation. Sender check.
 */
import { ipcMain } from 'electron';
import type { IpcMainInvokeEvent } from 'electron';
import { ProjectWorkspaceIpcChannels } from '../../shared/project-workspace-ipc-channels.js';
import { isSenderApproved } from '../security-policy.js';
import { BackendProjectWorkspaceClient } from './backend-project-workspace-client.js';
import {
  validateProjectCreate, validateProjectUpdate, validateProjectArchiveRestore,
  validateWorkspaceCreate, validateWorkspaceUpdate, validateWorkspaceArchiveRestore,
  validateWorkspaceListParams, validateSelectionRequest,
} from './project-workspace-validation.js';
import type { BackendLifecycleManager } from '../backend/backend-lifecycle-manager.js';

export function registerProjectWorkspaceIpc(manager: BackendLifecycleManager): () => void {
  const ch = ProjectWorkspaceIpcChannels;

  function handle(channel: string, fn: (event: IpcMainInvokeEvent, ...args: unknown[]) => Promise<unknown>) {
    ipcMain.removeHandler(channel);
    ipcMain.handle(channel, async (event, ...args) => {
      if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
      return fn(event, ...args);
    });
  }

  async function withClient<T>(fn: (client: BackendProjectWorkspaceClient) => Promise<T>): Promise<T> {
    return manager.withReadyBackendClient(async (backendClient) => {
      const client = BackendProjectWorkspaceClient.fromBackendClient(backendClient);
      return fn(client);
    });
  }

  handle(ch.PROJECTS_LIST, async (_e, raw) => {
    const opts = raw as { status?: string; q?: string; limit?: number } | undefined;
    return withClient(c => c.listProjects(opts ?? {}));
  });

  handle(ch.PROJECTS_CREATE, async (_e, raw) => {
    const req = validateProjectCreate(raw);
    return withClient(c => c.createProject(req));
  });

  handle(ch.PROJECTS_GET, async (_e, raw) => {
    if (typeof raw !== 'string') throw new Error('project_id required');
    return withClient(c => c.getProject(raw));
  });

  handle(ch.PROJECTS_UPDATE, async (_e, projectId, raw) => {
    if (typeof projectId !== 'string') throw new Error('project_id required');
    const req = validateProjectUpdate(raw);
    return withClient(c => c.updateProject(projectId, req));
  });

  handle(ch.PROJECTS_ARCHIVE, async (_e, projectId, raw) => {
    if (typeof projectId !== 'string') throw new Error('project_id required');
    const { expected_revision } = validateProjectArchiveRestore(raw);
    return withClient(c => c.archiveProject(projectId, expected_revision));
  });

  handle(ch.PROJECTS_RESTORE, async (_e, projectId, raw) => {
    if (typeof projectId !== 'string') throw new Error('project_id required');
    const { expected_revision } = validateProjectArchiveRestore(raw);
    return withClient(c => c.restoreProject(projectId, expected_revision));
  });

  handle(ch.WORKSPACES_LIST, async (_e, raw) => {
    const { projectId, ...opts } = validateWorkspaceListParams(raw);
    return withClient(c => c.listWorkspaces(projectId, opts));
  });

  handle(ch.WORKSPACES_CREATE, async (_e, projectId, raw) => {
    if (typeof projectId !== 'string') throw new Error('project_id required');
    const req = validateWorkspaceCreate(raw);
    return withClient(c => c.createWorkspace(projectId, req));
  });

  handle(ch.WORKSPACES_GET, async (_e, raw) => {
    if (typeof raw !== 'string') throw new Error('workspace_id required');
    return withClient(c => c.getWorkspace(raw));
  });

  handle(ch.WORKSPACES_UPDATE, async (_e, workspaceId, raw) => {
    if (typeof workspaceId !== 'string') throw new Error('workspace_id required');
    const req = validateWorkspaceUpdate(raw);
    return withClient(c => c.updateWorkspace(workspaceId, req));
  });

  handle(ch.WORKSPACES_ARCHIVE, async (_e, workspaceId, raw) => {
    if (typeof workspaceId !== 'string') throw new Error('workspace_id required');
    const { expected_revision } = validateWorkspaceArchiveRestore(raw);
    return withClient(c => c.archiveWorkspace(workspaceId, expected_revision));
  });

  handle(ch.WORKSPACES_RESTORE, async (_e, workspaceId, raw) => {
    if (typeof workspaceId !== 'string') throw new Error('workspace_id required');
    const { expected_revision } = validateWorkspaceArchiveRestore(raw);
    return withClient(c => c.restoreWorkspace(workspaceId, expected_revision));
  });

  handle(ch.WORKSPACES_GET_SELECTION, async () => {
    return withClient(c => c.getSelection());
  });

  handle(ch.WORKSPACES_SET_SELECTION, async (_e, raw) => {
    const req = validateSelectionRequest(raw);
    return withClient(c => c.setSelection(req));
  });

  return function cleanup() {
    Object.values(ch).forEach(channel => ipcMain.removeHandler(channel));
  };
}
