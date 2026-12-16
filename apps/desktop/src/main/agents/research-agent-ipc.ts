import type { IpcMain } from "electron";

import { RESEARCH_AGENT_IPC_CHANNELS } from "../../shared/research-agent-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendResearchAgentClient } from "./backend-research-agent-client.js";
import { validateResearchId, validateResearchObject } from "./research-agent-validation.js";

export function registerResearchAgentIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendResearchAgentClient(getConfig);

  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.GET_SETTINGS, () => client.getSettings());
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.UPDATE_SETTINGS, (_e, req: unknown) =>
    client.updateSettings(validateResearchObject(req, "research settings"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.GET_STATUS, () => client.getStatus());
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.ENABLE, () => client.enable());
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.DISABLE, () => client.disable());

  const pidFromQuery = (q: unknown): string | undefined =>
    q && typeof q === "object" && "project_id" in q
      ? validateResearchId((q as { project_id: unknown }).project_id, "project_id")
      : undefined;

  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.LIST_PROJECTS, (_e, q?: unknown) =>
    client.listProjects(pidFromQuery(q))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.CREATE_PROJECT, (_e, req: unknown) =>
    client.createProject(validateResearchObject(req, "create research project"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.GET_PROJECT, (_e, pid: unknown) =>
    client.getProject(validateResearchId(pid, "project_id"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.UPDATE_PROJECT, (_e, pid: unknown, req: unknown) =>
    client.updateProject(
      validateResearchId(pid, "project_id"),
      validateResearchObject(req, "update research project")
    )
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.GET_PLAN, (_e, pid: unknown) =>
    client.getPlan(validateResearchId(pid, "project_id"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.CREATE_PLAN, (_e, pid: unknown, req: unknown) =>
    client.createPlan(
      validateResearchId(pid, "project_id"),
      validateResearchObject(req, "create research plan")
    )
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.APPROVE_PLAN, (_e, pid: unknown) =>
    client.approvePlan(validateResearchId(pid, "project_id"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.LIST_SOURCES, (_e, pid: unknown) =>
    client.listSources(validateResearchId(pid, "project_id"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.DISCOVER_SOURCES, (_e, pid: unknown, req: unknown) =>
    client.discoverSources(
      validateResearchId(pid, "project_id"),
      validateResearchObject(req, "discover sources")
    )
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.ACCEPT_SOURCE, (_e, sid: unknown, reason?: unknown) =>
    client.acceptSource(
      validateResearchId(sid, "source_id"),
      typeof reason === "string" ? reason : undefined
    )
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.REJECT_SOURCE, (_e, sid: unknown, reason?: unknown) =>
    client.rejectSource(
      validateResearchId(sid, "source_id"),
      typeof reason === "string" ? reason : undefined
    )
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.LIST_EVIDENCE, (_e, pid: unknown) =>
    client.listEvidence(validateResearchId(pid, "project_id"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.LIST_CLAIMS, (_e, pid: unknown) =>
    client.listClaims(validateResearchId(pid, "project_id"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.LIST_CONTRADICTIONS, (_e, pid: unknown) =>
    client.listContradictions(validateResearchId(pid, "project_id"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.LIST_GAPS, (_e, pid: unknown) =>
    client.listGaps(validateResearchId(pid, "project_id"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.SYNTHESIZE, (_e, pid: unknown, req: unknown) =>
    client.synthesize(
      validateResearchId(pid, "project_id"),
      validateResearchObject(req, "synthesize research")
    )
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.LIST_REPORTS, (_e, pid: unknown) =>
    client.listReports(validateResearchId(pid, "project_id"))
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.EXPORT_REPORT, (_e, rid: unknown, req: unknown) =>
    client.exportReport(
      validateResearchId(rid, "report_id"),
      validateResearchObject(req, "export research report")
    )
  );
  ipcMain.handle(RESEARCH_AGENT_IPC_CHANNELS.CANCEL_TASK, (_e, tid: unknown) =>
    client.cancelTask(validateResearchId(tid, "task_id"))
  );
}
