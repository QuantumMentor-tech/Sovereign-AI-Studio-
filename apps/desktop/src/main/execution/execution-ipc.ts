import type { IpcMain } from "electron";

import { EXECUTION_IPC_CHANNELS } from "../../shared/execution-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendExecutionClient } from "./backend-execution-client.js";
import {
  validateExecutionId,
  validateRollbackRequest,
  validateStartExecutionRequest,
} from "./execution-validation.js";

export function registerExecutionIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendExecutionClient(getConfig);

  ipcMain.handle(EXECUTION_IPC_CHANNELS.START, async (_evt, rawRequest: unknown) => {
    try {
      return await client.startExecution(validateStartExecutionRequest(rawRequest));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid execution request." };
    }
  });

  ipcMain.handle(EXECUTION_IPC_CHANNELS.LIST, async (_evt, planId?: unknown) => {
    const validPlanId = typeof planId === "string" && planId.trim() ? planId.trim() : undefined;
    return client.listExecutions(validPlanId);
  });

  ipcMain.handle(EXECUTION_IPC_CHANNELS.GET, async (_evt, runId: unknown) => {
    try {
      return await client.getExecution(validateExecutionId(runId, "executionRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionRunId." };
    }
  });

  ipcMain.handle(EXECUTION_IPC_CHANNELS.LIST_STEPS, async (_evt, runId: unknown) => {
    try {
      return await client.listSteps(validateExecutionId(runId, "executionRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionRunId." };
    }
  });

  ipcMain.handle(EXECUTION_IPC_CHANNELS.LIST_OUTPUTS, async (_evt, runId: unknown) => {
    try {
      return await client.listOutputs(validateExecutionId(runId, "executionRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionRunId." };
    }
  });

  ipcMain.handle(EXECUTION_IPC_CHANNELS.CANCEL, async (_evt, runId: unknown) => {
    try {
      return await client.cancelExecution(validateExecutionId(runId, "executionRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionRunId." };
    }
  });

  ipcMain.handle(EXECUTION_IPC_CHANNELS.RESUME, async (_evt, runId: unknown) => {
    try {
      return await client.resumeExecution(validateExecutionId(runId, "executionRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionRunId." };
    }
  });

  ipcMain.handle(EXECUTION_IPC_CHANNELS.TERMINATE, async (_evt, runId: unknown) => {
    try {
      return await client.terminateExecution(validateExecutionId(runId, "executionRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionRunId." };
    }
  });

  ipcMain.handle(EXECUTION_IPC_CHANNELS.ROLLBACK, async (_evt, rawRollback: unknown) => {
    try {
      return await client.rollbackExecution(validateRollbackRequest(rawRollback));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid rollback request." };
    }
  });

  ipcMain.handle(EXECUTION_IPC_CHANNELS.RECOVERY_OPTIONS, async (_evt, runId: unknown) => {
    try {
      return await client.getRecoveryOptions(validateExecutionId(runId, "executionRunId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid executionRunId." };
    }
  });

  ipcMain.handle(
    EXECUTION_IPC_CHANNELS.APPROVE_CHECKPOINT,
    async (_evt, checkpointId: unknown, note?: unknown) => {
      try {
        return await client.decideCheckpoint(
          validateExecutionId(checkpointId, "checkpointId"),
          "approve",
          typeof note === "string" ? note : undefined
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid checkpointId." };
      }
    }
  );

  ipcMain.handle(
    EXECUTION_IPC_CHANNELS.REJECT_CHECKPOINT,
    async (_evt, checkpointId: unknown, note?: unknown) => {
      try {
        return await client.decideCheckpoint(
          validateExecutionId(checkpointId, "checkpointId"),
          "reject",
          typeof note === "string" ? note : undefined
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid checkpointId." };
      }
    }
  );

  ipcMain.handle(
    EXECUTION_IPC_CHANNELS.REQUEST_REVISION_CHECKPOINT,
    async (_evt, checkpointId: unknown, note?: unknown) => {
      try {
        return await client.decideCheckpoint(
          validateExecutionId(checkpointId, "checkpointId"),
          "request-revision",
          typeof note === "string" ? note : undefined
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid checkpointId." };
      }
    }
  );
}
