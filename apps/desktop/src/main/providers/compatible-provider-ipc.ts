/**
 * Electron-main IPC handlers for Compatible Providers — Step 42.
 */
import type { IpcMainInvokeEvent } from 'electron';
import { CompatibleProviderIpcChannels } from '../../shared/compatible-provider-ipc-channels.js';
import { BackendCompatibleProviderClient } from './backend-compatible-provider-client.js';
import { validateCredentialInput } from './provider-validation.js';
import {
  validateAllowlistIds,
  validateCompatibleCreate,
  validateCompatibleProviderId,
  validateCompatibleUpdate,
} from './compatible-provider-validation.js';

type GetConfig = () => { port: number; token: string } | null;

export function registerCompatibleProviderIpc(ipcMain: Electron.IpcMain, getConfig: GetConfig): void {
  const client = () => {
    const c = getConfig();
    return c ? new BackendCompatibleProviderClient(c) : null;
  };
  const err = (msg: string) => ({ error: msg });

  ipcMain.handle(CompatibleProviderIpcChannels.LIST, async (_: IpcMainInvokeEvent, includeArchived: unknown = false) => {
    if (typeof includeArchived !== 'boolean') return err('invalid_request');
    return client()?.list(includeArchived).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(CompatibleProviderIpcChannels.CREATE, async (_: IpcMainInvokeEvent, body: unknown) => {
    const validated = validateCompatibleCreate(body);
    if (!validated) return err('invalid_compatible_provider');
    return client()?.create(validated).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(CompatibleProviderIpcChannels.GET, async (_: IpcMainInvokeEvent, id: unknown) => {
    const pid = validateCompatibleProviderId(id);
    if (!pid) return err('invalid_compatible_provider_id');
    return client()?.get(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(CompatibleProviderIpcChannels.UPDATE, async (_: IpcMainInvokeEvent, id: unknown, body: unknown) => {
    const pid = validateCompatibleProviderId(id);
    if (!pid) return err('invalid_compatible_provider_id');
    const validated = validateCompatibleUpdate(body);
    if (!validated) return err('invalid_compatible_provider_update');
    return client()?.update(pid, validated).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(CompatibleProviderIpcChannels.ARCHIVE, async (_: IpcMainInvokeEvent, id: unknown) => {
    const pid = validateCompatibleProviderId(id);
    if (!pid) return err('invalid_compatible_provider_id');
    return client()?.archive(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(CompatibleProviderIpcChannels.RESTORE, async (_: IpcMainInvokeEvent, id: unknown) => {
    const pid = validateCompatibleProviderId(id);
    if (!pid) return err('invalid_compatible_provider_id');
    return client()?.restore(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(
    CompatibleProviderIpcChannels.SET_CREDENTIAL,
    async (_: IpcMainInvokeEvent, id: unknown, credential: unknown) => {
      const pid = validateCompatibleProviderId(id);
      if (!pid) return err('invalid_compatible_provider_id');
      const cred = validateCredentialInput(credential);
      if (cred === undefined) return err('invalid_credential');
      return client()?.setCredential(pid, cred).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(CompatibleProviderIpcChannels.TEST, async (_: IpcMainInvokeEvent, id: unknown) => {
    const pid = validateCompatibleProviderId(id);
    if (!pid) return err('invalid_compatible_provider_id');
    return client()?.testConnection(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(CompatibleProviderIpcChannels.REFRESH_MODELS, async (_: IpcMainInvokeEvent, id: unknown) => {
    const pid = validateCompatibleProviderId(id);
    if (!pid) return err('invalid_compatible_provider_id');
    return client()?.refreshModels(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(
    CompatibleProviderIpcChannels.SET_ALLOWLIST,
    async (_: IpcMainInvokeEvent, id: unknown, enabledModelIds: unknown) => {
      const pid = validateCompatibleProviderId(id);
      if (!pid) return err('invalid_compatible_provider_id');
      const ids = validateAllowlistIds(enabledModelIds);
      if (!ids) return err('invalid_allowlist');
      return client()?.setAllowlist(pid, ids).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );
}
