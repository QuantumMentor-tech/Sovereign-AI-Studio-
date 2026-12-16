import type { IpcMain } from "electron";

import { LONG_TERM_MEMORY_IPC_CHANNELS } from "../../shared/long-term-memory-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendLongTermMemoryClient } from "./backend-long-term-memory-client.js";
import {
  validateLongTermId,
  validateObjectPayload,
  validateOptionalRevision,
} from "./long-term-memory-validation.js";

export function registerLongTermMemoryIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendLongTermMemoryClient(getConfig);

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.GET_SETTINGS, async (_evt, profileId: unknown) => {
    try {
      const id = profileId ? validateLongTermId(profileId, "userProfileId") : "default";
      return await client.getSettings(id);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid userProfileId." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.UPDATE_SETTINGS, async (_evt, req: unknown) => {
    try {
      return await client.updateSettings(validateObjectPayload(req, "settings"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid settings request." };
    }
  });

  ipcMain.handle(
    LONG_TERM_MEMORY_IPC_CHANNELS.LIST_ITEMS,
    async (_evt, profileId: unknown, filters: unknown) => {
      try {
        const id = profileId ? validateLongTermId(profileId, "userProfileId") : "default";
        const f = filters && typeof filters === "object" ? (filters as Record<string, string | boolean | undefined>) : undefined;
        return await client.listItems(id, f);
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid list request." };
      }
    }
  );

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.CREATE_ITEM, async (_evt, req: unknown) => {
    try {
      return await client.createItem(validateObjectPayload(req, "create item"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid create item request." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.GET_ITEM, async (_evt, itemId: unknown) => {
    try {
      return await client.getItem(validateLongTermId(itemId, "longTermMemoryId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid longTermMemoryId." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.UPDATE_ITEM, async (_evt, itemId: unknown, req: unknown) => {
    try {
      return await client.updateItem(
        validateLongTermId(itemId, "longTermMemoryId"),
        validateObjectPayload(req, "update item")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid update item request." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.ARCHIVE_ITEM, async (_evt, itemId: unknown, rev: unknown) => {
    try {
      return await client.archiveItem(
        validateLongTermId(itemId, "longTermMemoryId"),
        validateOptionalRevision(rev)
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid archive request." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.RESTORE_ITEM, async (_evt, itemId: unknown, rev: unknown) => {
    try {
      return await client.restoreItem(
        validateLongTermId(itemId, "longTermMemoryId"),
        validateOptionalRevision(rev)
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid restore request." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.DELETE_ITEM, async (_evt, itemId: unknown, rev: unknown) => {
    try {
      return await client.deleteItem(
        validateLongTermId(itemId, "longTermMemoryId"),
        validateOptionalRevision(rev)
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid delete request." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.DELETE_ALL, async (_evt, profileId: unknown, phrase: unknown) => {
    try {
      const id = profileId ? validateLongTermId(profileId, "userProfileId") : "default";
      if (typeof phrase !== "string" || !phrase.trim()) throw new Error("Confirmation phrase required.");
      return await client.deleteAll(id, phrase.trim());
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid delete-all request." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.LIST_REVISIONS, async (_evt, itemId: unknown) => {
    try {
      return await client.listRevisions(validateLongTermId(itemId, "longTermMemoryId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid longTermMemoryId." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.LIST_SOURCES, async (_evt, itemId: unknown) => {
    try {
      return await client.listSources(validateLongTermId(itemId, "longTermMemoryId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid longTermMemoryId." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.PROMOTE_FROM_SESSION, async (_evt, req: unknown) => {
    try {
      return await client.promoteFromSession(validateObjectPayload(req, "promote request"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid promote request." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.LIST_PROMOTIONS, async (_evt, profileId: unknown) => {
    try {
      const id = profileId ? validateLongTermId(profileId, "userProfileId") : "default";
      return await client.listPromotions(id);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid promotions request." };
    }
  });

  ipcMain.handle(
    LONG_TERM_MEMORY_IPC_CHANNELS.LIST_CONFLICTS,
    async (_evt, profileId: unknown, state: unknown) => {
      try {
        const id = profileId ? validateLongTermId(profileId, "userProfileId") : "default";
        const s = typeof state === "string" ? state : undefined;
        return await client.listConflicts(id, s);
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid conflicts request." };
      }
    }
  );

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.RESOLVE_CONFLICT, async (_evt, conflictId: unknown, req: unknown) => {
    try {
      return await client.resolveConflict(
        validateLongTermId(conflictId, "conflictId"),
        validateObjectPayload(req, "resolve conflict")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid conflict resolve request." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.SELECT_CONTEXT, async (_evt, req: unknown) => {
    try {
      return await client.selectContext(validateObjectPayload(req, "select context"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid select context request." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.LIST_USE_RECORDS, async (_evt, filters: unknown) => {
    try {
      const f = filters && typeof filters === "object" ? (filters as { user_profile_id?: string; session_id?: string }) : undefined;
      return await client.listUseRecords(f);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid use-records request." };
    }
  });

  ipcMain.handle(LONG_TERM_MEMORY_IPC_CHANNELS.EXPORT, async (_evt, profileId: unknown, fmt: unknown) => {
    try {
      const id = profileId ? validateLongTermId(profileId, "userProfileId") : "default";
      const f = typeof fmt === "string" ? fmt : "json";
      return await client.exportMemories(id, f);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid export request." };
    }
  });

  ipcMain.handle(
    LONG_TERM_MEMORY_IPC_CHANNELS.PREVIEW_IMPORT,
    async (_evt, profileId: unknown, content: unknown, fmt: unknown) => {
      try {
        const id = profileId ? validateLongTermId(profileId, "userProfileId") : "default";
        if (typeof content !== "string" || !content.trim()) throw new Error("Import content required.");
        const f = typeof fmt === "string" ? fmt : "json";
        return await client.previewImport(id, content, f);
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid import preview request." };
      }
    }
  );

  ipcMain.handle(
    LONG_TERM_MEMORY_IPC_CHANNELS.COMMIT_IMPORT,
    async (_evt, profileId: unknown, content: unknown, fmt: unknown) => {
      try {
        const id = profileId ? validateLongTermId(profileId, "userProfileId") : "default";
        if (typeof content !== "string" || !content.trim()) throw new Error("Import content required.");
        const f = typeof fmt === "string" ? fmt : "json";
        return await client.commitImport(id, content, f);
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid import commit request." };
      }
    }
  );
}
