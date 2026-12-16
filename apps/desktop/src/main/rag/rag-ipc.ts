import { dialog, type IpcMain } from "electron";

import { RAG_IPC_CHANNELS } from "../../shared/rag-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendRagClient } from "./backend-rag-client.js";
import { saveRagEvidenceExport } from "./rag-export-dialog.js";
import { validateRagId, validateRagObject } from "./rag-validation.js";

export function registerRagIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendRagClient(getConfig);

  ipcMain.handle(RAG_IPC_CHANNELS.GET_SETTINGS, () => client.getSettings());

  ipcMain.handle(RAG_IPC_CHANNELS.UPDATE_SETTINGS, async (_evt, req: unknown) => {
    try {
      return await client.updateSettings(validateRagObject(req, "rag settings"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid settings request." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.PREVIEW_CONTEXT, async (_evt, req: unknown) => {
    try {
      return await client.previewContext(validateRagObject(req, "context preview"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid context preview request." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.CREATE_RUN, async (_evt, req: unknown) => {
    try {
      return await client.createRun(validateRagObject(req, "create rag run"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid RAG run request." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.LIST_RUNS, async (_evt, query: unknown) => {
    const q = query && typeof query === "object" ? (query as Record<string, string | undefined>) : undefined;
    return client.listRuns(q);
  });

  ipcMain.handle(RAG_IPC_CHANNELS.GET_RUN, async (_evt, ragRunId: unknown) => {
    try {
      return await client.getRun(validateRagId(ragRunId, "ragRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid ragRunId." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.CANCEL_RUN, async (_evt, ragRunId: unknown) => {
    try {
      return await client.cancelRun(validateRagId(ragRunId, "ragRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid cancel request." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.GET_EVIDENCE, async (_evt, ragRunId: unknown) => {
    try {
      return await client.getEvidence(validateRagId(ragRunId, "ragRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid ragRunId." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.GET_CONTEXT, async (_evt, ragRunId: unknown) => {
    try {
      return await client.getContext(validateRagId(ragRunId, "ragRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid ragRunId." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.GET_CLAIMS, async (_evt, ragRunId: unknown) => {
    try {
      return await client.getClaims(validateRagId(ragRunId, "ragRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid ragRunId." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.GET_CITATIONS, async (_evt, ragRunId: unknown) => {
    try {
      return await client.getCitations(validateRagId(ragRunId, "ragRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid ragRunId." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.GET_VALIDATION, async (_evt, ragRunId: unknown) => {
    try {
      return await client.getValidation(validateRagId(ragRunId, "ragRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid ragRunId." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.APPROVE_EXTERNAL_TRANSFER, async (_evt, ragRunId: unknown, req: unknown) => {
    try {
      return await client.approveExternalTransfer(
        validateRagId(ragRunId, "ragRunId"),
        validateRagObject(req, "approve external transfer")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid approval request." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.REJECT_EXTERNAL_TRANSFER, async (_evt, ragRunId: unknown) => {
    try {
      return await client.rejectExternalTransfer(validateRagId(ragRunId, "ragRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid reject request." };
    }
  });

  ipcMain.handle(RAG_IPC_CHANNELS.EXPORT_EVIDENCE, async (_evt, ragRunId: unknown, req: unknown) => {
    try {
      const rid = validateRagId(ragRunId, "ragRunId");
      const body = req && typeof req === "object" ? (req as { export_format?: string; use_dialog?: boolean }) : {};
      const fmt = body.export_format || "json";
      const res = await client.exportEvidence(rid, fmt);
      if (res.ok && res.data && body.use_dialog) {
        const saved = await saveRagEvidenceExport(dialog, rid, res.data.content, fmt);
        return { ok: true, data: { ...res.data, ...saved } };
      }
      return res;
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Export failed." };
    }
  });
}
