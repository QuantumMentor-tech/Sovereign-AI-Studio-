/**
 * Model profile IPC handlers — Step 34.
 * Typed operations. No arbitrary runtime arguments.
 */
import type { IpcMainInvokeEvent } from 'electron';
import { ModelProfileIpcChannels } from '../../shared/model-profile-ipc-channels.js';
import { BackendModelProfileClient } from './backend-model-profile-client.js';
import {
  validateContextSize, validateFamilyCreate, validateFamilyId, validateFamilyUpdate,
  validateModelId, validateProfileCreate, validateProfileId, validateProfileUpdate,
  validateProjectId, validateVariantUpdate,
} from './model-profile-validation.js';

type GetConfig = () => { port: number; token: string } | null;

export function registerModelProfileIpc(ipcMain: Electron.IpcMain, getConfig: GetConfig): void {
  const client = () => { const c = getConfig(); return c ? new BackendModelProfileClient(c) : null; };
  const err = (msg: string) => ({ error: msg });

  ipcMain.handle(ModelProfileIpcChannels.LIST, async (_: IpcMainInvokeEvent, modelId: unknown, includeArchived: unknown = false) => {
    const mid = validateModelId(modelId); if (!mid) return err('invalid_model_id');
    if (typeof includeArchived !== 'boolean') return err('invalid_request');
    return client()?.listProfiles(mid, includeArchived).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.CREATE, async (_: IpcMainInvokeEvent, modelId: unknown, body: unknown) => {
    const mid = validateModelId(modelId); if (!mid) return err('invalid_model_id');
    const validated = validateProfileCreate(body); if (!validated) return err('invalid_request');
    return client()?.createProfile(mid, validated).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.GET, async (_: IpcMainInvokeEvent, profileId: unknown) => {
    const pid = validateProfileId(profileId); if (!pid) return err('invalid_profile_id');
    return client()?.getProfile(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.UPDATE, async (_: IpcMainInvokeEvent, profileId: unknown, body: unknown) => {
    const pid = validateProfileId(profileId); if (!pid) return err('invalid_profile_id');
    const validated = validateProfileUpdate(body); if (!validated) return err('invalid_request');
    return client()?.updateProfile(pid, validated).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.DUPLICATE, async (_: IpcMainInvokeEvent, profileId: unknown, newName: unknown) => {
    const pid = validateProfileId(profileId); if (!pid) return err('invalid_profile_id');
    if (typeof newName !== 'string' || !newName) return err('invalid_name');
    return client()?.duplicateProfile(pid, newName).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.ARCHIVE, async (_: IpcMainInvokeEvent, profileId: unknown) => {
    const pid = validateProfileId(profileId); if (!pid) return err('invalid_profile_id');
    return client()?.archiveProfile(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.RESTORE, async (_: IpcMainInvokeEvent, profileId: unknown) => {
    const pid = validateProfileId(profileId); if (!pid) return err('invalid_profile_id');
    return client()?.restoreProfile(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.SET_DEFAULT, async (_: IpcMainInvokeEvent, profileId: unknown, rev: unknown) => {
    const pid = validateProfileId(profileId); if (!pid) return err('invalid_profile_id');
    const revision = typeof rev === 'number' ? rev : 0;
    return client()?.setDefault(pid, revision).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.GET_COMPATIBILITY, async (_: IpcMainInvokeEvent, profileId: unknown) => {
    const pid = validateProfileId(profileId); if (!pid) return err('invalid_profile_id');
    return client()?.getCompatibility(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.RECOMMEND, async (_: IpcMainInvokeEvent, modelId: unknown) => {
    const mid = validateModelId(modelId); if (!mid) return err('invalid_model_id');
    return client()?.recommend(mid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.TEST, async (_: IpcMainInvokeEvent, profileId: unknown) => {
    const pid = validateProfileId(profileId); if (!pid) return err('invalid_profile_id');
    return client()?.testProfile(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.GET_VARIANT, async (_: IpcMainInvokeEvent, modelId: unknown) => {
    const mid = validateModelId(modelId); if (!mid) return err('invalid_model_id');
    return client()?.getVariant(mid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.UPDATE_VARIANT, async (_: IpcMainInvokeEvent, modelId: unknown, body: unknown) => {
    const mid = validateModelId(modelId); if (!mid) return err('invalid_model_id');
    const validated = validateVariantUpdate(body); if (!validated) return err('invalid_request');
    return client()?.updateVariant(mid, validated).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.LIST_FAMILIES, async (_: IpcMainInvokeEvent, projectId: unknown) => {
    const pid = validateProjectId(projectId); if (!pid) return err('invalid_project_id');
    return client()?.listFamilies(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.CREATE_FAMILY, async (_: IpcMainInvokeEvent, body: unknown) => {
    const validated = validateFamilyCreate(body); if (!validated) return err('invalid_request');
    return client()?.createFamily(validated).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.GET_FAMILY, async (_: IpcMainInvokeEvent, familyId: unknown) => {
    const fid = validateFamilyId(familyId); if (!fid) return err('invalid_family_id');
    return client()?.getFamily(fid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.UPDATE_FAMILY, async (_: IpcMainInvokeEvent, familyId: unknown, body: unknown) => {
    const fid = validateFamilyId(familyId); if (!fid) return err('invalid_family_id');
    const validated = validateFamilyUpdate(body); if (!validated) return err('invalid_request');
    return client()?.updateFamily(fid, validated).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.ASSIGN_VARIANT, async (_: IpcMainInvokeEvent, familyId: unknown, modelId: unknown) => {
    const fid = validateFamilyId(familyId); if (!fid) return err('invalid_family_id');
    const mid = validateModelId(modelId); if (!mid) return err('invalid_model_id');
    return client()?.assignVariant(fid, mid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(ModelProfileIpcChannels.GET_MEMORY_ESTIMATE, async (_: IpcMainInvokeEvent, modelId: unknown, contextSize: unknown) => {
    const mid = validateModelId(modelId); if (!mid) return err('invalid_model_id');
    const context = validateContextSize(contextSize); if (context === null) return err('invalid_context_size');
    return client()?.getMemoryEstimate(mid, context).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
}
