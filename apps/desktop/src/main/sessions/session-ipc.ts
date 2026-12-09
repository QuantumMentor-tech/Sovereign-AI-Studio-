/**
 * Typed IPC handlers for Step 35: Prompt templates, generation presets, and local sessions.
 * No generic backend proxy. No arbitrary runtime arguments.
 */
import type { IpcMainInvokeEvent } from 'electron';
import { SessionIpcChannels } from '../../shared/session-ipc-channels.js';
import { BackendSessionClient } from './backend-session-client.js';
import {
  validateContextPreviewRequest,
  validatePresetCompatibilityRequest,
  validatePresetCreate,
  validatePresetFilter,
  validatePresetUpdate,
  validatePromptTemplateCreate,
  validatePromptTemplateFilter,
  validatePromptTemplateUpdate,
  validateRevision,
  validateSafeId,
  validateSessionCreate,
  validateSessionFilter,
  validateSessionGenerateRequest,
  validateSessionUpdate,
} from './session-validation.js';

type GetConfig = () => { port: number; token: string } | null;

export function registerSessionIpc(ipcMain: Electron.IpcMain, getConfig: GetConfig): void {
  const client = () => {
    const c = getConfig();
    return c ? new BackendSessionClient(c) : null;
  };
  const err = (msg: string) => ({ error: msg });

  // Prompt templates
  ipcMain.handle(SessionIpcChannels.PROMPT_TEMPLATE_LIST, async (_: IpcMainInvokeEvent, filter?: unknown) => {
    const f = validatePromptTemplateFilter(filter);
    if (!f) return err('invalid_filter');
    return client()?.listPromptTemplates(f).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PROMPT_TEMPLATE_CREATE, async (_: IpcMainInvokeEvent, body: unknown) => {
    const v = validatePromptTemplateCreate(body);
    if (!v) return err('invalid_request');
    return client()?.createPromptTemplate(v).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PROMPT_TEMPLATE_GET, async (_: IpcMainInvokeEvent, templateId: unknown) => {
    const tid = validateSafeId(templateId);
    if (!tid) return err('invalid_template_id');
    return client()?.getPromptTemplate(tid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PROMPT_TEMPLATE_UPDATE, async (_: IpcMainInvokeEvent, templateId: unknown, body: unknown) => {
    const tid = validateSafeId(templateId);
    if (!tid) return err('invalid_template_id');
    const v = validatePromptTemplateUpdate(body);
    if (!v) return err('invalid_request');
    return client()?.updatePromptTemplate(tid, v).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PROMPT_TEMPLATE_ARCHIVE, async (_: IpcMainInvokeEvent, templateId: unknown, expectedRevision: unknown) => {
    const tid = validateSafeId(templateId);
    const rev = validateRevision(expectedRevision);
    if (!tid || !rev) return err('invalid_request');
    return client()?.archivePromptTemplate(tid, rev).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PROMPT_TEMPLATE_RESTORE, async (_: IpcMainInvokeEvent, templateId: unknown, expectedRevision: unknown) => {
    const tid = validateSafeId(templateId);
    const rev = validateRevision(expectedRevision);
    if (!tid || !rev) return err('invalid_request');
    return client()?.restorePromptTemplate(tid, rev).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  // Generation presets
  ipcMain.handle(SessionIpcChannels.PRESET_LIST, async (_: IpcMainInvokeEvent, filter?: unknown) => {
    const f = validatePresetFilter(filter);
    if (!f) return err('invalid_filter');
    return client()?.listPresets(f).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PRESET_CREATE, async (_: IpcMainInvokeEvent, body: unknown) => {
    const v = validatePresetCreate(body);
    if (!v) return err('invalid_request');
    return client()?.createPreset(v).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PRESET_GET, async (_: IpcMainInvokeEvent, presetId: unknown) => {
    const pid = validateSafeId(presetId);
    if (!pid) return err('invalid_preset_id');
    return client()?.getPreset(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PRESET_UPDATE, async (_: IpcMainInvokeEvent, presetId: unknown, body: unknown) => {
    const pid = validateSafeId(presetId);
    if (!pid) return err('invalid_preset_id');
    const v = validatePresetUpdate(body);
    if (!v) return err('invalid_request');
    return client()?.updatePreset(pid, v).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PRESET_ARCHIVE, async (_: IpcMainInvokeEvent, presetId: unknown, expectedRevision: unknown) => {
    const pid = validateSafeId(presetId);
    const rev = validateRevision(expectedRevision);
    if (!pid || !rev) return err('invalid_request');
    return client()?.archivePreset(pid, rev).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PRESET_RESTORE, async (_: IpcMainInvokeEvent, presetId: unknown, expectedRevision: unknown) => {
    const pid = validateSafeId(presetId);
    const rev = validateRevision(expectedRevision);
    if (!pid || !rev) return err('invalid_request');
    return client()?.restorePreset(pid, rev).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.PRESET_COMPATIBILITY, async (_: IpcMainInvokeEvent, presetId: unknown, body: unknown) => {
    const pid = validateSafeId(presetId);
    const v = validatePresetCompatibilityRequest(body);
    if (!pid || !v) return err('invalid_request');
    return client()?.checkPresetCompatibility(pid, v).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  // Sessions
  ipcMain.handle(SessionIpcChannels.SESSION_LIST, async (_: IpcMainInvokeEvent, filter?: unknown) => {
    const f = validateSessionFilter(filter);
    if (!f) return err('invalid_filter');
    return client()?.listSessions(f).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.SESSION_CREATE, async (_: IpcMainInvokeEvent, body: unknown) => {
    const v = validateSessionCreate(body);
    if (!v) return err('invalid_request');
    return client()?.createSession(v).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.SESSION_GET, async (_: IpcMainInvokeEvent, sessionId: unknown) => {
    const sid = validateSafeId(sessionId);
    if (!sid) return err('invalid_session_id');
    return client()?.getSession(sid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.SESSION_UPDATE, async (_: IpcMainInvokeEvent, sessionId: unknown, body: unknown) => {
    const sid = validateSafeId(sessionId);
    if (!sid) return err('invalid_session_id');
    const v = validateSessionUpdate(body);
    if (!v) return err('invalid_request');
    return client()?.updateSession(sid, v).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.SESSION_ARCHIVE, async (_: IpcMainInvokeEvent, sessionId: unknown, expectedRevision: unknown) => {
    const sid = validateSafeId(sessionId);
    const rev = validateRevision(expectedRevision);
    if (!sid || !rev) return err('invalid_request');
    return client()?.archiveSession(sid, rev).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.SESSION_RESTORE, async (_: IpcMainInvokeEvent, sessionId: unknown, expectedRevision: unknown) => {
    const sid = validateSafeId(sessionId);
    const rev = validateRevision(expectedRevision);
    if (!sid || !rev) return err('invalid_request');
    return client()?.restoreSession(sid, rev).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.SESSION_LIST_MESSAGES, async (_: IpcMainInvokeEvent, sessionId: unknown) => {
    const sid = validateSafeId(sessionId);
    if (!sid) return err('invalid_session_id');
    return client()?.listMessages(sid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.SESSION_CONTEXT_PREVIEW, async (_: IpcMainInvokeEvent, sessionId: unknown, body?: unknown) => {
    const sid = validateSafeId(sessionId);
    const v = validateContextPreviewRequest(body);
    if (!sid || !v) return err('invalid_request');
    return client()?.previewContext(sid, v).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
  ipcMain.handle(SessionIpcChannels.SESSION_GENERATE, async (_: IpcMainInvokeEvent, sessionId: unknown, body: unknown) => {
    const sid = validateSafeId(sessionId);
    const v = validateSessionGenerateRequest(body);
    if (!sid || !v) return err('invalid_request');
    return client()?.generateResponse(sid, v).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });
}
