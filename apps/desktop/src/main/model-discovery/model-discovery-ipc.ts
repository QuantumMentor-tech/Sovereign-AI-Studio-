/**
 * Model discovery IPC handler registration — Step 32.
 * Nine typed operations. No generic backend proxy. No renderer-supplied paths.
 * All source paths resolved via one-time tokens from native dialogs.
 */
import type { BrowserWindow, IpcMainInvokeEvent } from 'electron';
import { ModelDiscoveryIpcChannels } from '../../shared/model-discovery-ipc-channels.js';
import { BackendModelDiscoveryClient } from './backend-model-discovery-client.js';

export type GetConfig = () => { port: number; token: string } | null;
export type ConsumeDiscoveryToken = (token: string) => { absolute_path: string; source_kind: string } | null;

export function registerModelDiscoveryIpc(
  ipcMain: Electron.IpcMain,
  getWindow: () => BrowserWindow | null,
  getConfig: GetConfig,
  consumeToken: ConsumeDiscoveryToken,
): void {
  function _client(): BackendModelDiscoveryClient | null {
    const cfg = getConfig();
    if (!cfg) return null;
    return new BackendModelDiscoveryClient(cfg);
  }

  // Native dialog — select source
  ipcMain.handle(
    ModelDiscoveryIpcChannels.SELECT_SOURCE,
    async (_event: IpcMainInvokeEvent, sourceKind: unknown) => {
      const win = getWindow();
      if (!win) return { cancelled: true };
      const kind = sourceKind === 'single-file' ? 'single-file' : 'directory';
      const { dialog } = await import('electron');
      if (kind === 'directory') {
        const result = await dialog.showOpenDialog(win, {
          title: 'Select Model Directory',
          properties: ['openDirectory'],
        });
        if (result.canceled || !result.filePaths[0]) return { cancelled: true };
        const { createBackupToken } = await import('../backup/backup-path-token-store.js');
        const token = createBackupToken('import-input', result.filePaths[0]);
        const path = require('node:path');
        return {
          selection_token: token,
          safe_name: path.basename(result.filePaths[0]),
          source_kind: 'directory',
          expires_at: new Date(Date.now() + 5 * 60 * 1000).toISOString(),
        };
      } else {
        const result = await dialog.showOpenDialog(win, {
          title: 'Select Model File',
          filters: [
            { name: 'Model Files', extensions: ['gguf', 'safetensors', 'pt', 'pth', 'onnx', 'bin'] },
          ],
          properties: ['openFile'],
        });
        if (result.canceled || !result.filePaths[0]) return { cancelled: true };
        const { createBackupToken } = await import('../backup/backup-path-token-store.js');
        const token = createBackupToken('import-input', result.filePaths[0]);
        const path = require('node:path');
        return {
          selection_token: token,
          safe_name: path.basename(result.filePaths[0]),
          source_kind: 'single-file',
          expires_at: new Date(Date.now() + 5 * 60 * 1000).toISOString(),
        };
      }
    },
  );

  // Start discovery (consumes token)
  ipcMain.handle(
    ModelDiscoveryIpcChannels.START,
    async (_event: IpcMainInvokeEvent, token: unknown, projectId: unknown, workspaceId: unknown) => {
      if (typeof token !== 'string' || typeof projectId !== 'string') return { error: 'invalid_parameters' };
      const consumed = consumeToken(token);
      if (!consumed) return { error: 'invalid_token' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.startDiscovery(
        projectId,
        typeof workspaceId === 'string' ? workspaceId : null,
        consumed.absolute_path,
        consumed.source_kind,
      );
    },
  );

  ipcMain.handle(ModelDiscoveryIpcChannels.LIST_RUNS, async (_event, projectId: unknown) => {
    if (typeof projectId !== 'string') return [];
    const client = _client();
    if (!client) return [];
    return client.listRuns(projectId).catch(() => []);
  });

  ipcMain.handle(ModelDiscoveryIpcChannels.GET_RUN, async (_event, runId: unknown) => {
    if (typeof runId !== 'string') return null;
    const client = _client();
    if (!client) return null;
    return client.getRun(runId).catch(() => null);
  });

  ipcMain.handle(ModelDiscoveryIpcChannels.LIST_CANDIDATES, async (_event, runId: unknown) => {
    if (typeof runId !== 'string') return [];
    const client = _client();
    if (!client) return [];
    return client.listCandidates(runId).catch(() => []);
  });

  ipcMain.handle(
    ModelDiscoveryIpcChannels.REGISTER_CANDIDATE,
    async (_event, candidateId: unknown, projectId: unknown, workspaceId: unknown, displayName: unknown) => {
      if (typeof candidateId !== 'string' || typeof projectId !== 'string') return { error: 'invalid_parameters' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.registerCandidate(
        candidateId, projectId,
        typeof workspaceId === 'string' ? workspaceId : null,
        typeof displayName === 'string' ? displayName : null,
      ).catch((e: Error) => ({ error: e.message }));
    },
  );

  ipcMain.handle(ModelDiscoveryIpcChannels.IGNORE_CANDIDATE, async (_event, candidateId: unknown) => {
    if (typeof candidateId !== 'string') return { error: 'invalid_parameters' };
    const client = _client();
    if (!client) return { error: 'backend_unavailable' };
    return client.ignoreCandidate(candidateId).catch((e: Error) => ({ error: e.message }));
  });

  ipcMain.handle(ModelDiscoveryIpcChannels.REFRESH_SOURCE, async (_event, modelId: unknown) => {
    if (typeof modelId !== 'string') return { error: 'invalid_parameters' };
    const client = _client();
    if (!client) return { error: 'backend_unavailable' };
    return client.refreshSource(modelId).catch((e: Error) => ({ error: e.message }));
  });

  ipcMain.handle(ModelDiscoveryIpcChannels.GET_METADATA, async (_event, modelId: unknown) => {
    if (typeof modelId !== 'string') return null;
    const client = _client();
    if (!client) return null;
    return client.getMetadata(modelId).catch(() => null);
  });
}
