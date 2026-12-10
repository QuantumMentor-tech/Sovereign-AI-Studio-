/**
 * Electron-main IPC handlers for Unified External LLM Providers — Step 38.
 */
import type { IpcMainInvokeEvent } from 'electron';
import { ProviderIpcChannels } from '../../shared/provider-ipc-channels.js';
import { BackendProviderClient } from './backend-provider-client.js';
import {
  validateCredentialInput,
  validateGenerateRequest,
  validateProviderId,
  validateSafeId,
} from './provider-validation.js';

type GetConfig = () => { port: number; token: string } | null;

export function registerProviderIpc(ipcMain: Electron.IpcMain, getConfig: GetConfig): void {
  const client = () => {
    const c = getConfig();
    return c ? new BackendProviderClient(c) : null;
  };
  const err = (msg: string) => ({ error: msg });

  ipcMain.handle(ProviderIpcChannels.LIST, async () => {
    return client()?.listProviders().catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(
    ProviderIpcChannels.SET_ENABLED,
    async (_: IpcMainInvokeEvent, providerId: unknown, enabled: unknown) => {
      const pid = validateProviderId(providerId);
      if (!pid) return err('invalid_provider_id');
      if (typeof enabled !== 'boolean') return err('invalid_enabled_flag');
      return client()?.setEnabled(pid, enabled).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    ProviderIpcChannels.SET_CREDENTIAL,
    async (_: IpcMainInvokeEvent, providerId: unknown, credential: unknown) => {
      const pid = validateProviderId(providerId);
      if (!pid) return err('invalid_provider_id');
      const cred = validateCredentialInput(credential);
      if (cred === undefined) return err('invalid_credential');
      return client()?.setCredential(pid, cred).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    ProviderIpcChannels.PROBE,
    async (_: IpcMainInvokeEvent, providerId: unknown) => {
      const pid = validateProviderId(providerId);
      if (!pid) return err('invalid_provider_id');
      return client()?.probeProvider(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    ProviderIpcChannels.LIST_MODELS,
    async (_: IpcMainInvokeEvent, providerId: unknown) => {
      const pid = validateProviderId(providerId);
      if (!pid) return err('invalid_provider_id');
      return client()?.listModels(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    ProviderIpcChannels.REFRESH_MODELS,
    async (_: IpcMainInvokeEvent, providerId: unknown) => {
      const pid = validateProviderId(providerId);
      if (!pid) return err('invalid_provider_id');
      return client()?.refreshModels(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    ProviderIpcChannels.GENERATE,
    async (_: IpcMainInvokeEvent, providerId: unknown, payload: unknown) => {
      const pid = validateProviderId(providerId);
      if (!pid) return err('invalid_provider_id');
      const req = validateGenerateRequest(payload);
      if (!req) return err('invalid_generate_request');
      return client()?.generate(pid, req).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    ProviderIpcChannels.CANCEL,
    async (_: IpcMainInvokeEvent, providerId: unknown, requestId: unknown) => {
      const pid = validateProviderId(providerId);
      if (!pid) return err('invalid_provider_id');
      const rid = validateSafeId(requestId);
      if (!rid) return err('invalid_request_id');
      return client()?.cancel(pid, rid).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    ProviderIpcChannels.LIST_USAGE,
    async (_: IpcMainInvokeEvent, providerId: unknown, limit: unknown = 50) => {
      let pid: string | undefined;
      if (providerId !== undefined && providerId !== null && providerId !== '') {
        const validated = validateProviderId(providerId);
        if (!validated) return err('invalid_provider_id');
        pid = validated;
      }
      const lim = typeof limit === 'number' && Number.isInteger(limit) ? Math.max(1, Math.min(limit, 100)) : 50;
      return client()?.listUsage(pid, lim).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );
}
