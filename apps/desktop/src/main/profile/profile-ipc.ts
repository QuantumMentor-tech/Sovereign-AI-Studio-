/**
 * Profile and preferences IPC registration — Step 26.
 * 4 channels: profile:get, profile:update, preferences:get, preferences:update.
 * Strict validation. Sender check. No generic invoke.
 */
import { ipcMain } from 'electron';
import type { IpcMainInvokeEvent } from 'electron';
import { ProfileIpcChannels } from '../../shared/profile-ipc-channels.js';
import { isSenderApproved } from '../security-policy.js';
import { BackendProfileClient } from './backend-profile-client.js';
import { validateProfileUpdateRequest, validatePreferencesPatchRequest } from './profile-payload-validation.js';
import type { BackendLifecycleManager } from '../backend/backend-lifecycle-manager.js';

export function registerProfileIpc(manager: BackendLifecycleManager): () => void {
  // ── profile:get ────────────────────────────────────────────────────────────
  ipcMain.removeHandler(ProfileIpcChannels.PROFILE_GET);
  ipcMain.handle(ProfileIpcChannels.PROFILE_GET, async (event: IpcMainInvokeEvent, ...args) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (args.length > 0) throw new Error('Unexpected arguments');
    return manager.withReadyBackendClient(async (client) => {
      const profileClient = BackendProfileClient.fromBackendClient(client);
      return profileClient.getProfile();
    });
  });

  // ── profile:update ─────────────────────────────────────────────────────────
  ipcMain.removeHandler(ProfileIpcChannels.PROFILE_UPDATE);
  ipcMain.handle(ProfileIpcChannels.PROFILE_UPDATE, async (event: IpcMainInvokeEvent, raw: unknown, ...rest) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (rest.length > 0) throw new Error('Unexpected arguments');
    const validated = validateProfileUpdateRequest(raw);
    return manager.withReadyBackendClient(async (client) => {
      const profileClient = BackendProfileClient.fromBackendClient(client);
      return profileClient.updateProfile(validated);
    });
  });

  // ── preferences:get ────────────────────────────────────────────────────────
  ipcMain.removeHandler(ProfileIpcChannels.PREFERENCES_GET);
  ipcMain.handle(ProfileIpcChannels.PREFERENCES_GET, async (event: IpcMainInvokeEvent, ...args) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (args.length > 0) throw new Error('Unexpected arguments');
    return manager.withReadyBackendClient(async (client) => {
      const profileClient = BackendProfileClient.fromBackendClient(client);
      return profileClient.getPreferences();
    });
  });

  // ── preferences:update ─────────────────────────────────────────────────────
  ipcMain.removeHandler(ProfileIpcChannels.PREFERENCES_UPDATE);
  ipcMain.handle(ProfileIpcChannels.PREFERENCES_UPDATE, async (event: IpcMainInvokeEvent, raw: unknown, ...rest) => {
    if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
    if (rest.length > 0) throw new Error('Unexpected arguments');
    const validated = validatePreferencesPatchRequest(raw);
    return manager.withReadyBackendClient(async (client) => {
      const profileClient = BackendProfileClient.fromBackendClient(client);
      return profileClient.updatePreferences(validated);
    });
  });

  return function cleanup() {
    ipcMain.removeHandler(ProfileIpcChannels.PROFILE_GET);
    ipcMain.removeHandler(ProfileIpcChannels.PROFILE_UPDATE);
    ipcMain.removeHandler(ProfileIpcChannels.PREFERENCES_GET);
    ipcMain.removeHandler(ProfileIpcChannels.PREFERENCES_UPDATE);
  };
}
