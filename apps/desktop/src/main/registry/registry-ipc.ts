/**
 * Registry IPC registration — Step 28.
 * 7 channels. Strict kind validation. Token resolution. No raw paths to renderer.
 */
import { ipcMain } from 'electron';
import type { IpcMainInvokeEvent } from 'electron';
import { RegistryIpcChannels } from '../../shared/registry-ipc-channels.js';
import { isSenderApproved } from '../security-policy.js';
import { BackendRegistryClient } from './backend-registry-client.js';
import { selectSourceFile } from './source-selection-service.js';
import { consumeSelectionToken } from './source-selection-token-store.js';
import type { RegistryEntityKind, RegistryStatusOperation } from '../../shared/registry-contracts.js';
import type { BackendLifecycleManager } from '../backend/backend-lifecycle-manager.js';

const VALID_KINDS = new Set<RegistryEntityKind>(['model', 'dataset', 'artifact']);
const VALID_OPS = new Set<RegistryStatusOperation>(['archive', 'restore']);

function validateKind(v: unknown): RegistryEntityKind {
  if (typeof v !== 'string' || !VALID_KINDS.has(v as RegistryEntityKind)) {
    throw new Error(`Invalid entity kind: ${String(v)}`);
  }
  return v as RegistryEntityKind;
}

function resolveTokenInBody(body: unknown, kind: RegistryEntityKind): Record<string, unknown> {
  if (typeof body !== 'object' || body === null) return {};
  const b = body as Record<string, unknown>;
  const result = { ...b };
  delete result['selection_token'];
  delete result['absolute_path'];
  delete result['source_path'];
  // Resolve token → path
  const token = b['selection_token'];
  if (typeof token === 'string') {
    const resolved = consumeSelectionToken(token, kind);
    if (resolved) {
      result['source_path'] = resolved.absolute_path;
      result['source_name'] = resolved.safe_name;
      result['size_bytes'] = resolved.size_bytes;
    } else {
      throw new Error('source_selection_expired_or_invalid');
    }
  }
  return result;
}

export function registerRegistryIpc(manager: BackendLifecycleManager): () => void {
  const ch = RegistryIpcChannels;

  function handle(channel: string, fn: (event: IpcMainInvokeEvent, ...args: unknown[]) => Promise<unknown>) {
    ipcMain.removeHandler(channel);
    ipcMain.handle(channel, async (event, ...args) => {
      if (!isSenderApproved(event.senderFrame)) throw new Error('IPC sender not approved');
      return fn(event, ...args);
    });
  }

  async function withClient<T>(fn: (c: BackendRegistryClient) => Promise<T>): Promise<T> {
    return manager.withReadyBackendClient(async (backendClient) => {
      return fn(BackendRegistryClient.fromBackendClient(backendClient));
    });
  }

  handle(ch.SELECT_SOURCE, async (_e, rawKind) => {
    const kind = validateKind(rawKind);
    return selectSourceFile(kind);
  });

  handle(ch.LIST, async (_e, rawKind, rawQuery) => {
    const kind = validateKind(rawKind);
    const query = rawQuery as import('../../shared/registry-contracts.js').RegistryListQuery;
    return withClient(c => c.list(kind, query));
  });

  handle(ch.CREATE, async (_e, rawKind, rawBody) => {
    const kind = validateKind(rawKind);
    const body = resolveTokenInBody(rawBody, kind);
    return withClient(c => c.create(kind, body));
  });

  handle(ch.GET, async (_e, rawKind, rawId) => {
    const kind = validateKind(rawKind);
    if (typeof rawId !== 'string') throw new Error('id must be a string');
    return withClient(c => c.get(kind, rawId));
  });

  handle(ch.UPDATE, async (_e, rawKind, rawId, rawBody) => {
    const kind = validateKind(rawKind);
    if (typeof rawId !== 'string') throw new Error('id must be a string');
    const body = resolveTokenInBody(rawBody, kind);
    return withClient(c => c.update(kind, rawId, body));
  });

  handle(ch.CHANGE_STATUS, async (_e, rawKind, rawId, rawOp, rawRev) => {
    const kind = validateKind(rawKind);
    if (typeof rawId !== 'string') throw new Error('id must be a string');
    const op = rawOp as string;
    if (!VALID_OPS.has(op as RegistryStatusOperation)) throw new Error(`Invalid operation: ${op}`);
    const rev = typeof rawRev === 'number' ? rawRev : 1;
    return withClient(c => c.changeStatus(kind, rawId, op as RegistryStatusOperation, rev));
  });

  handle(ch.REFRESH, async (_e, rawKind, rawId) => {
    const kind = validateKind(rawKind);
    if (typeof rawId !== 'string') throw new Error('id must be a string');
    return withClient(c => c.refresh(kind, rawId));
  });

  return function cleanup() {
    Object.values(ch).forEach(channel => ipcMain.removeHandler(channel));
  };
}
