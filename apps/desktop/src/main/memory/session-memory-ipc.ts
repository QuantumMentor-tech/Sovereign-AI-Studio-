import type { IpcMain } from "electron";

import { SESSION_MEMORY_IPC_CHANNELS } from "../../shared/session-memory-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendSessionMemoryClient } from "./backend-session-memory-client.js";
import { validateMemoryId, validateMemoryRevision } from "./session-memory-validation.js";

export function registerSessionMemoryIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendSessionMemoryClient(getConfig);

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.GET_SETTINGS, async (_evt, sessionId: unknown) => {
    try {
      return await client.getSettings(validateMemoryId(sessionId, "sessionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sessionId." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.UPDATE_SETTINGS, async (_evt, sessionId: unknown, req: unknown) => {
    try {
      if (!req || typeof req !== "object") throw new Error("Invalid settings payload.");
      return await client.updateSettings(validateMemoryId(sessionId, "sessionId"), req as Record<string, unknown>);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid settings request." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.LIST_ITEMS, async (_evt, sessionId: unknown, query?: unknown) => {
    try {
      const status =
        query && typeof query === "object" && typeof (query as { status?: unknown }).status === "string"
          ? (query as { status: string }).status
          : undefined;
      return await client.listItems(validateMemoryId(sessionId, "sessionId"), status);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sessionId." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.GET_ITEM, async (_evt, sessionId: unknown, itemId: unknown) => {
    try {
      return await client.getItem(
        validateMemoryId(sessionId, "sessionId"),
        validateMemoryId(itemId, "memoryItemId")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid identifiers." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.EXTRACT_CANDIDATES, async (_evt, sessionId: unknown, req: unknown) => {
    try {
      if (!req || typeof req !== "object") throw new Error("Invalid extract payload.");
      return await client.extractCandidates(validateMemoryId(sessionId, "sessionId"), req as Record<string, unknown>);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid extract request." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.LIST_CANDIDATES, async (_evt, sessionId: unknown, query?: unknown) => {
    try {
      const status =
        query && typeof query === "object" && typeof (query as { status?: unknown }).status === "string"
          ? (query as { status: string }).status
          : undefined;
      return await client.listCandidates(validateMemoryId(sessionId, "sessionId"), status);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sessionId." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.APPROVE_CANDIDATE, async (_evt, sessionId: unknown, candId: unknown, req: unknown) => {
    try {
      if (!req || typeof req !== "object") throw new Error("Invalid approve payload.");
      return await client.approveCandidate(
        validateMemoryId(sessionId, "sessionId"),
        validateMemoryId(candId, "candidateId"),
        req as Record<string, unknown>
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid approveCandidate." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.REJECT_CANDIDATE, async (_evt, sessionId: unknown, candId: unknown, rev: unknown) => {
    try {
      return await client.rejectCandidate(
        validateMemoryId(sessionId, "sessionId"),
        validateMemoryId(candId, "candidateId"),
        validateMemoryRevision(rev)
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid rejectCandidate." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.UPDATE_ITEM, async (_evt, sessionId: unknown, itemId: unknown, req: unknown) => {
    try {
      if (!req || typeof req !== "object") throw new Error("Invalid update payload.");
      return await client.updateItem(
        validateMemoryId(sessionId, "sessionId"),
        validateMemoryId(itemId, "memoryItemId"),
        req as Record<string, unknown>
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid updateItem." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.DELETE_ITEM, async (_evt, sessionId: unknown, itemId: unknown, req: unknown) => {
    try {
      const rev =
        req && typeof req === "object"
          ? validateMemoryRevision((req as { expected_revision?: unknown }).expected_revision)
          : validateMemoryRevision(req);
      return await client.deleteItem(
        validateMemoryId(sessionId, "sessionId"),
        validateMemoryId(itemId, "memoryItemId"),
        rev
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid deleteItem." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.MARK_CONTRADICTED, async (_evt, sessionId: unknown, itemId: unknown, req: unknown) => {
    try {
      const rev =
        req && typeof req === "object"
          ? validateMemoryRevision((req as { expected_revision?: unknown }).expected_revision)
          : validateMemoryRevision(req);
      return await client.markContradicted(
        validateMemoryId(sessionId, "sessionId"),
        validateMemoryId(itemId, "memoryItemId"),
        rev
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid markContradicted." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.LIST_SUMMARIES, async (_evt, sessionId: unknown) => {
    try {
      return await client.listSummaries(validateMemoryId(sessionId, "sessionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sessionId." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.CREATE_SUMMARY, async (_evt, sessionId: unknown, req: unknown) => {
    try {
      if (!req || typeof req !== "object") throw new Error("Invalid summary payload.");
      return await client.createSummary(validateMemoryId(sessionId, "sessionId"), req as Record<string, unknown>);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid createSummary." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.COMPACT, async (_evt, sessionId: unknown, req: unknown) => {
    try {
      if (!req || typeof req !== "object") throw new Error("Invalid compact payload.");
      return await client.compact(validateMemoryId(sessionId, "sessionId"), req as Record<string, unknown>);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid compact." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.PREVIEW_CONTEXT, async (_evt, sessionId: unknown) => {
    try {
      return await client.previewContext(validateMemoryId(sessionId, "sessionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sessionId." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.LIST_CONFLICTS, async (_evt, sessionId: unknown) => {
    try {
      return await client.listConflicts(validateMemoryId(sessionId, "sessionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sessionId." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.RESOLVE_CONFLICT, async (_evt, sessionId: unknown, conflictId: unknown, req: unknown) => {
    try {
      if (!req || typeof req !== "object") throw new Error("Invalid resolveConflict payload.");
      return await client.resolveConflict(
        validateMemoryId(sessionId, "sessionId"),
        validateMemoryId(conflictId, "conflictId"),
        req as Record<string, unknown>
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid resolveConflict." };
    }
  });

  ipcMain.handle(SESSION_MEMORY_IPC_CHANNELS.EXPORT, async (_evt, sessionId: unknown, req: unknown) => {
    try {
      const fmt =
        req && typeof req === "object" && typeof (req as { export_format?: unknown }).export_format === "string"
          ? (req as { export_format: string }).export_format
          : "json";
      return await client.exportMemory(validateMemoryId(sessionId, "sessionId"), fmt);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid export." };
    }
  });
}
