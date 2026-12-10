/**
 * Typed IPC handlers & SSE stream forwarding for Step 36.
 * Electron main owns stream lifecycle. No generic SSE or arbitrary runtime flags.
 */
import type { IpcMainInvokeEvent, WebContents } from 'electron';
import { GenerationIpcChannels } from '../../shared/generation-ipc-channels.js';
import type { GenerationEventEnvelope } from '../../shared/generation-contracts.js';
import { validateSafeId, validateSessionGenerateRequest } from '../sessions/session-validation.js';
import { BackendGenerationClient } from './backend-generation-client.js';
import { GenerationEventStreamClient } from './generation-event-stream.js';

type GetConfig = () => { port: number; token: string } | null;
type GetTargets = () => WebContents[];

export function registerGenerationIpc(
  ipcMain: Electron.IpcMain,
  getConfig: GetConfig,
  getTargets?: GetTargets,
): () => void {
  const client = () => {
    const c = getConfig();
    return c ? new BackendGenerationClient(c) : null;
  };
  const err = (msg: string) => ({ error: msg });

  let streamClient: GenerationEventStreamClient | null = null;
  const ensureStreamStarted = () => {
    if (streamClient || !getTargets) return;
    streamClient = new GenerationEventStreamClient(getConfig, (ev: GenerationEventEnvelope) => {
      for (const wc of getTargets()) {
        if (!wc.isDestroyed()) {
          wc.send(GenerationIpcChannels.EVENT, ev);
        }
      }
    });
    streamClient.start();
  };

  ipcMain.handle(
    GenerationIpcChannels.START_STREAM,
    async (_: IpcMainInvokeEvent, sessionId: unknown, body: unknown) => {
      const sid = validateSafeId(sessionId);
      const req = validateSessionGenerateRequest(body);
      if (!sid || !req) return err('invalid_request');
      ensureStreamStarted();
      return client()?.startStream(sid, req).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(GenerationIpcChannels.GET, async (_: IpcMainInvokeEvent, generationRunId: unknown) => {
    const gid = validateSafeId(generationRunId);
    if (!gid) return err('invalid_generation_run_id');
    return client()?.getSnapshot(gid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(GenerationIpcChannels.CANCEL, async (_: IpcMainInvokeEvent, generationRunId: unknown) => {
    const gid = validateSafeId(generationRunId);
    if (!gid) return err('invalid_generation_run_id');
    return client()?.cancel(gid).catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  return () => {
    streamClient?.stop();
    streamClient = null;
  };
}
