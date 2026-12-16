import type { IpcMain } from "electron";

import { CODING_AGENT_IPC_CHANNELS } from "../../shared/coding-agent-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendCodingAgentClient } from "./backend-coding-agent-client.js";
import { CodingAgentEventStore } from "./coding-agent-event-store.js";
import { validateCodingId, validateCodingObject } from "./coding-agent-validation.js";

export function registerCodingAgentIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendCodingAgentClient(getConfig);
  const events = new CodingAgentEventStore();

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.GET_SETTINGS, () => client.getSettings());
  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.UPDATE_SETTINGS, async (_e, req: unknown) => {
    try {
      return await client.updateSettings(validateCodingObject(req, "coding settings"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid settings." };
    }
  });
  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.GET_STATUS, () => client.getStatus());
  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.ENABLE, () => client.enable());
  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.DISABLE, () => client.disable());

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.CREATE_TASK, async (_e, req: unknown) => {
    try {
      const res = await client.createTask(validateCodingObject(req, "create coding task"));
      if (res.ok && res.data) events.record("coding_task_created", res.data.task_id);
      return res;
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid task." };
    }
  });

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.LIST_TASKS, (_e, query?: unknown) => {
    const pid =
      query && typeof query === "object" && "project_id" in query
        ? validateCodingId((query as { project_id: unknown }).project_id, "project_id")
        : undefined;
    return client.listTasks(pid);
  });

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.GET_TASK, (_e, taskId: unknown) =>
    client.getTask(validateCodingId(taskId, "task_id"))
  );

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.CANCEL_TASK, async (_e, taskId: unknown) => {
    const tid = validateCodingId(taskId, "task_id");
    const res = await client.cancelTask(tid);
    if (res.ok) events.record("coding_task_cancelled", tid);
    return res;
  });

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.GET_BASELINE, (_e, taskId: unknown) =>
    client.getBaseline(validateCodingId(taskId, "task_id"))
  );

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.GET_PLAN, (_e, taskId: unknown) =>
    client.getPlan(validateCodingId(taskId, "task_id"))
  );

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.UPDATE_PLAN, (_e, taskId: unknown, req: unknown) =>
    client.updatePlan(
      validateCodingId(taskId, "task_id"),
      validateCodingObject(req, "update plan")
    )
  );

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.APPROVE_PLAN, async (_e, taskId: unknown, req?: unknown) => {
    const tid = validateCodingId(taskId, "task_id");
    const obj = req ? validateCodingObject(req, "approve plan") : {};
    const res = await client.approvePlan(tid, obj);
    if (res.ok) events.record("plan_approved", tid);
    return res;
  });

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.REJECT_PLAN, async (_e, taskId: unknown, expectedRevision?: unknown) => {
    const tid = validateCodingId(taskId, "task_id");
    const res = await client.rejectPlan(
      tid,
      typeof expectedRevision === "number" ? { expected_revision: expectedRevision } : {}
    );
    if (res.ok) events.record("plan_rejected", tid);
    return res;
  });

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.LIST_CHANGES, (_e, taskId: unknown) =>
    client.listChanges(validateCodingId(taskId, "task_id"))
  );

  ipcMain.handle(
    CODING_AGENT_IPC_CHANNELS.APPROVE_CHANGE,
    async (_e, taskId: unknown, changeId: unknown, req?: unknown) => {
      const tid = validateCodingId(taskId, "task_id");
      const cid = validateCodingId(changeId, "change_id");
      const obj = req ? validateCodingObject(req, "approve change") : {};
      const res = await client.approveChange(tid, cid, obj);
      if (res.ok) events.record("change_approved", tid);
      return res;
    }
  );

  ipcMain.handle(
    CODING_AGENT_IPC_CHANNELS.REJECT_CHANGE,
    async (_e, taskId: unknown, changeId: unknown, expectedRevision?: unknown) => {
      const tid = validateCodingId(taskId, "task_id");
      const cid = validateCodingId(changeId, "change_id");
      const res = await client.rejectChange(
        tid,
        cid,
        typeof expectedRevision === "string" ? { expected_revision: expectedRevision } : {}
      );
      if (res.ok) events.record("change_rejected", tid);
      return res;
    }
  );

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.LIST_TESTS, (_e, taskId: unknown) =>
    client.listTests(validateCodingId(taskId, "task_id"))
  );

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.RUN_TESTS, async (_e, taskId: unknown, req: unknown) => {
    const tid = validateCodingId(taskId, "task_id");
    const res = await client.runTests(tid, validateCodingObject(req, "run tests"));
    if (res.ok) events.record("test_run_completed", tid);
    return res;
  });

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.GET_REVIEW, (_e, taskId: unknown) =>
    client.getReview(validateCodingId(taskId, "task_id"))
  );

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.LIST_GIT_PROPOSALS, (_e, taskId: unknown) =>
    client.listGitProposals(validateCodingId(taskId, "task_id"))
  );

  ipcMain.handle(CODING_AGENT_IPC_CHANNELS.GET_COMPLETION_REPORT, (_e, taskId: unknown) =>
    client.getCompletionReport(validateCodingId(taskId, "task_id"))
  );
}
