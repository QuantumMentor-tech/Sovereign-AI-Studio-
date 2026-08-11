/**
 * Runtime IPC handler registration — Step 33.
 * Seven typed operations. No executable paths, flags, or environment from renderer.
 */
import type { IpcMainInvokeEvent } from 'electron';
import { RuntimeIpcChannels } from '../../shared/runtime-ipc-channels.js';
import { BackendRuntimeClient } from './backend-runtime-client.js';
import {
  validateGenerateOnceRequest, validateModelId, validateAdapterId,
  FIXED_SMOKE_TEST_PROMPT,
} from './runtime-validation.js';

type GetConfig = () => { port: number; token: string } | null;

export function registerRuntimeIpc(
  ipcMain: Electron.IpcMain,
  getConfig: GetConfig,
): void {
  function _client(): BackendRuntimeClient | null {
    const cfg = getConfig();
    if (!cfg) return null;
    return new BackendRuntimeClient(cfg);
  }

  ipcMain.handle(
    RuntimeIpcChannels.LIST_ADAPTERS,
    async () => {
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.listAdapters().catch((e: Error) => ({ error: e.message }));
    },
  );

  ipcMain.handle(
    RuntimeIpcChannels.PROBE_ADAPTERS,
    async () => {
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.probeAdapters().catch((e: Error) => ({ error: e.message }));
    },
  );

  ipcMain.handle(
    RuntimeIpcChannels.GET_COMPATIBILITY,
    async (_event: IpcMainInvokeEvent, modelId: unknown, adapterId?: unknown) => {
      const mid = validateModelId(modelId);
      if (!mid) return { error: 'invalid_model_id' };
      const aid = adapterId !== undefined ? validateAdapterId(adapterId) : undefined;
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.getCompatibility(mid, aid ?? undefined)
        .catch((e: Error) => ({ error: e.message }));
    },
  );

  ipcMain.handle(
    RuntimeIpcChannels.PREPARE_MODEL,
    async (_event: IpcMainInvokeEvent, modelId: unknown, adapterId: unknown) => {
      const mid = validateModelId(modelId);
      const aid = validateAdapterId(adapterId);
      if (!mid || !aid) return { error: 'invalid_parameters' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.prepareModel(mid, aid).catch((e: Error) => ({ error: e.message }));
    },
  );

  ipcMain.handle(
    RuntimeIpcChannels.GENERATE_ONCE,
    async (_event: IpcMainInvokeEvent, request: unknown) => {
      const validated = validateGenerateOnceRequest(request);
      if (!validated) return { error: 'invalid_request' };
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.generateOnce(validated).catch((e: Error) => ({ error: e.message }));
    },
  );

  ipcMain.handle(
    RuntimeIpcChannels.STOP,
    async () => {
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.stopRuntime().catch((e: Error) => ({ error: e.message }));
    },
  );

  ipcMain.handle(
    RuntimeIpcChannels.GET_STATUS,
    async () => {
      const client = _client();
      if (!client) return { error: 'backend_unavailable' };
      return client.getStatus().catch((e: Error) => ({ error: e.message }));
    },
  );
}
