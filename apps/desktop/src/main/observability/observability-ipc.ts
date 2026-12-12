import type { IpcMain } from "electron";

import { OBSERVABILITY_IPC_CHANNELS } from "../../shared/observability-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendObservabilityClient } from "./backend-observability-client.js";
import { saveDiagnosticArchiveWithDialog } from "./diagnostic-export-dialog.js";
import {
  validateObsId,
  validateRetentionPolicyRequest,
  validateTaskHistoryQuery,
} from "./observability-validation.js";

export function registerObservabilityIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendObservabilityClient(getConfig);

  ipcMain.handle(OBSERVABILITY_IPC_CHANNELS.LIST_TASK_HISTORY, async (_evt, query?: unknown) =>
    client.listTaskHistory(validateTaskHistoryQuery(query))
  );

  ipcMain.handle(OBSERVABILITY_IPC_CHANNELS.GET_TASK_HISTORY, async (_evt, taskId: unknown) => {
    try {
      return await client.getTaskHistory(validateObsId(taskId, "taskRequestId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid taskRequestId." };
    }
  });

  ipcMain.handle(OBSERVABILITY_IPC_CHANNELS.GET_TRACE, async (_evt, traceId: unknown) => {
    try {
      return await client.getTrace(validateObsId(traceId, "traceId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid traceId." };
    }
  });

  ipcMain.handle(
    OBSERVABILITY_IPC_CHANNELS.LIST_EVENTS,
    async (_evt, traceId: unknown, query?: { limit?: number }) => {
      try {
        return await client.listEvents(validateObsId(traceId, "traceId"), query?.limit);
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid traceId." };
      }
    }
  );

  ipcMain.handle(OBSERVABILITY_IPC_CHANNELS.LIST_SPANS, async (_evt, traceId: unknown) => {
    try {
      return await client.listSpans(validateObsId(traceId, "traceId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid traceId." };
    }
  });

  ipcMain.handle(OBSERVABILITY_IPC_CHANNELS.LIST_DECISIONS, async (_evt, traceId: unknown) => {
    try {
      return await client.listDecisions(validateObsId(traceId, "traceId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid traceId." };
    }
  });

  ipcMain.handle(OBSERVABILITY_IPC_CHANNELS.LIST_TRANSITIONS, async (_evt, traceId: unknown) => {
    try {
      return await client.listTransitions(validateObsId(traceId, "traceId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid traceId." };
    }
  });

  ipcMain.handle(
    OBSERVABILITY_IPC_CHANNELS.GET_PERFORMANCE_SUMMARY,
    async (_evt, query?: { metric_name?: string }) =>
      client.getPerformanceSummary(query?.metric_name)
  );

  ipcMain.handle(
    OBSERVABILITY_IPC_CHANNELS.LIST_AUDIT_EVENTS,
    async (_evt, query?: { limit?: number }) => client.listAuditEvents(query?.limit)
  );

  ipcMain.handle(OBSERVABILITY_IPC_CHANNELS.GET_RETENTION_POLICY, async () =>
    client.getRetentionPolicy()
  );

  ipcMain.handle(OBSERVABILITY_IPC_CHANNELS.UPDATE_RETENTION_POLICY, async (_evt, req: unknown) => {
    try {
      return await client.updateRetentionPolicy(validateRetentionPolicyRequest(req));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid retention policy." };
    }
  });

  ipcMain.handle(OBSERVABILITY_IPC_CHANNELS.RUN_RETENTION, async () => client.runRetention());

  ipcMain.handle(
    OBSERVABILITY_IPC_CHANNELS.EXPORT_DIAGNOSTICS,
    async (_evt, req?: { limit?: number }) => {
      const res = await client.exportDiagnostics(req);
      if (!res.ok || !res.data) {
        return res;
      }
      const saveResult = await saveDiagnosticArchiveWithDialog(
        res.data.archive_base64,
        `sovereign-diagnostics-${res.data.export.export_id.slice(0, 8)}`
      );
      return {
        ok: true,
        data: {
          export: res.data.export,
          saved: saveResult.saved,
          cancelled: saveResult.cancelled,
        },
      };
    }
  );

  ipcMain.handle(OBSERVABILITY_IPC_CHANNELS.LIST_DIAGNOSTIC_EXPORTS, async () =>
    client.listDiagnosticExports()
  );
}
