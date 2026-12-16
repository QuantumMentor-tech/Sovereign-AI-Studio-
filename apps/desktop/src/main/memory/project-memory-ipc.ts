import type { IpcMain } from "electron";

import { PROJECT_MEMORY_IPC_CHANNELS } from "../../shared/project-memory-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendProjectMemoryClient } from "./backend-project-memory-client.js";
import {
  validateOptionalRevisionNumber,
  validateProjectPayloadObject,
  validateProjectScopedId,
} from "./project-memory-validation.js";

export function registerProjectMemoryIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendProjectMemoryClient(getConfig);

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.GET_SETTINGS, async (_evt, projectId: unknown) => {
    try {
      return await client.getSettings(validateProjectScopedId(projectId, "projectId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid projectId." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.UPDATE_SETTINGS, async (_evt, projectId: unknown, req: unknown) => {
    try {
      return await client.updateSettings(
        validateProjectScopedId(projectId, "projectId"),
        validateProjectPayloadObject(req, "settings")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid settings request." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.LIST_ITEMS, async (_evt, projectId: unknown, filters: unknown) => {
    try {
      const f = filters && typeof filters === "object" ? (filters as Record<string, string | boolean | undefined>) : undefined;
      return await client.listItems(validateProjectScopedId(projectId, "projectId"), f);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid list request." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.CREATE_ITEM, async (_evt, projectId: unknown, req: unknown) => {
    try {
      return await client.createItem(
        validateProjectScopedId(projectId, "projectId"),
        validateProjectPayloadObject(req, "create item")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid create item request." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.GET_ITEM, async (_evt, projectId: unknown, memoryId: unknown) => {
    try {
      return await client.getItem(
        validateProjectScopedId(projectId, "projectId"),
        validateProjectScopedId(memoryId, "memoryId")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid item lookup." };
    }
  });

  ipcMain.handle(
    PROJECT_MEMORY_IPC_CHANNELS.UPDATE_ITEM,
    async (_evt, projectId: unknown, memoryId: unknown, req: unknown) => {
      try {
        return await client.updateItem(
          validateProjectScopedId(projectId, "projectId"),
          validateProjectScopedId(memoryId, "memoryId"),
          validateProjectPayloadObject(req, "update item")
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid update item request." };
      }
    }
  );

  ipcMain.handle(
    PROJECT_MEMORY_IPC_CHANNELS.DELETE_ITEM,
    async (_evt, projectId: unknown, memoryId: unknown, expectedRevision: unknown) => {
      try {
        return await client.deleteItem(
          validateProjectScopedId(projectId, "projectId"),
          validateProjectScopedId(memoryId, "memoryId"),
          validateOptionalRevisionNumber(expectedRevision)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid delete request." };
      }
    }
  );

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.CREATE_PROMOTION, async (_evt, projectId: unknown, req: unknown) => {
    try {
      return await client.createPromotion(
        validateProjectScopedId(projectId, "projectId"),
        validateProjectPayloadObject(req, "promotion")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid promotion request." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.LIST_PROMOTIONS, async (_evt, projectId: unknown) => {
    try {
      return await client.listPromotions(validateProjectScopedId(projectId, "projectId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid promotions request." };
    }
  });

  ipcMain.handle(
    PROJECT_MEMORY_IPC_CHANNELS.APPROVE_PROMOTION,
    async (_evt, projectId: unknown, promotionId: unknown) => {
      try {
        return await client.approvePromotion(
          validateProjectScopedId(projectId, "projectId"),
          validateProjectScopedId(promotionId, "promotionId")
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid approve promotion request." };
      }
    }
  );

  ipcMain.handle(
    PROJECT_MEMORY_IPC_CHANNELS.REJECT_PROMOTION,
    async (_evt, projectId: unknown, promotionId: unknown, reason: unknown) => {
      try {
        const r = typeof reason === "string" && reason.trim() ? reason.trim() : "rejected_by_user";
        return await client.rejectPromotion(
          validateProjectScopedId(projectId, "projectId"),
          validateProjectScopedId(promotionId, "promotionId"),
          r
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid reject promotion request." };
      }
    }
  );

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.LIST_DECISIONS, async (_evt, projectId: unknown, status: unknown) => {
    try {
      return await client.listDecisions(
        validateProjectScopedId(projectId, "projectId"),
        typeof status === "string" ? status : undefined
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid list decisions request." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.CREATE_DECISION, async (_evt, projectId: unknown, req: unknown) => {
    try {
      return await client.createDecision(
        validateProjectScopedId(projectId, "projectId"),
        validateProjectPayloadObject(req, "decision")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid create decision request." };
    }
  });

  ipcMain.handle(
    PROJECT_MEMORY_IPC_CHANNELS.UPDATE_DECISION,
    async (_evt, projectId: unknown, decisionId: unknown, req: unknown) => {
      try {
        return await client.updateDecision(
          validateProjectScopedId(projectId, "projectId"),
          validateProjectScopedId(decisionId, "decisionId"),
          validateProjectPayloadObject(req, "update decision")
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid update decision request." };
      }
    }
  );

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.LIST_CONFLICTS, async (_evt, projectId: unknown, state: unknown) => {
    try {
      return await client.listConflicts(
        validateProjectScopedId(projectId, "projectId"),
        typeof state === "string" ? state : undefined
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid list conflicts request." };
    }
  });

  ipcMain.handle(
    PROJECT_MEMORY_IPC_CHANNELS.RESOLVE_CONFLICT,
    async (_evt, projectId: unknown, conflictId: unknown, req: unknown) => {
      try {
        return await client.resolveConflict(
          validateProjectScopedId(projectId, "projectId"),
          validateProjectScopedId(conflictId, "conflictId"),
          validateProjectPayloadObject(req, "resolve conflict")
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid resolve conflict request." };
      }
    }
  );

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.CHECK_STALENESS, async (_evt, projectId: unknown, req: unknown) => {
    try {
      return await client.checkStaleness(
        validateProjectScopedId(projectId, "projectId"),
        validateProjectPayloadObject(req, "staleness check")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid staleness check request." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.PREVIEW_CONTEXT, async (_evt, projectId: unknown, req: unknown) => {
    try {
      return await client.previewContext(
        validateProjectScopedId(projectId, "projectId"),
        validateProjectPayloadObject(req, "context preview")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid context preview request." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.LIST_USE_RECORDS, async (_evt, projectId: unknown, sessionId: unknown) => {
    try {
      return await client.listUseRecords(
        validateProjectScopedId(projectId, "projectId"),
        typeof sessionId === "string" ? sessionId : undefined
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid use-records request." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.EXPORT, async (_evt, projectId: unknown, fmt: unknown) => {
    try {
      return await client.exportProjectMemory(
        validateProjectScopedId(projectId, "projectId"),
        typeof fmt === "string" ? fmt : "json"
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid export request." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.PREVIEW_IMPORT, async (_evt, projectId: unknown, req: unknown) => {
    try {
      return await client.previewImport(
        validateProjectScopedId(projectId, "projectId"),
        validateProjectPayloadObject(req, "import preview")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid import preview request." };
    }
  });

  ipcMain.handle(PROJECT_MEMORY_IPC_CHANNELS.APPLY_IMPORT, async (_evt, projectId: unknown, req: unknown) => {
    try {
      return await client.applyImport(
        validateProjectScopedId(projectId, "projectId"),
        validateProjectPayloadObject(req, "import apply")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid import apply request." };
    }
  });
}
