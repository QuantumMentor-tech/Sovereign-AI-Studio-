import type { IpcMain } from "electron";

import { MARKETING_AGENT_IPC_CHANNELS } from "../../shared/marketing-agent-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendMarketingAgentClient } from "./backend-marketing-agent-client.js";
import { validateMarketingId, validateMarketingObject } from "./marketing-agent-validation.js";

export function registerMarketingAgentIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendMarketingAgentClient(getConfig);

  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.GET_SETTINGS, () => client.getSettings());
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.UPDATE_SETTINGS, (_e, req: unknown) =>
    client.updateSettings(validateMarketingObject(req, "marketing settings"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.GET_STATUS, () => client.getStatus());
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.ENABLE, () => client.enable());
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.DISABLE, () => client.disable());

  const pidFromQuery = (q: unknown): string | undefined =>
    q && typeof q === "object" && "project_id" in q
      ? validateMarketingId((q as { project_id: unknown }).project_id, "project_id")
      : undefined;

  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.LIST_BRANDS, (_e, q?: unknown) =>
    client.listBrands(pidFromQuery(q))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.CREATE_BRAND, (_e, req: unknown) =>
    client.createBrand(validateMarketingObject(req, "create brand"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.LIST_AUDIENCES, (_e, q?: unknown) =>
    client.listAudiences(pidFromQuery(q))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.CREATE_AUDIENCE, (_e, req: unknown) =>
    client.createAudience(validateMarketingObject(req, "create audience"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.LIST_SEO_AUDITS, (_e, q?: unknown) =>
    client.listSeoAudits(pidFromQuery(q))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.CREATE_SEO_AUDIT, (_e, req: unknown) =>
    client.createSeoAudit(validateMarketingObject(req, "create seo audit"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.GET_SEO_AUDIT, (_e, aid: unknown) =>
    client.getSeoAudit(validateMarketingId(aid, "audit_id"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.LIST_KEYWORD_PLANS, (_e, q?: unknown) =>
    client.listKeywordPlans(pidFromQuery(q))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.CREATE_KEYWORD_PLAN, (_e, req: unknown) =>
    client.createKeywordPlan(validateMarketingObject(req, "create keyword plan"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.LIST_CONTENT_BRIEFS, (_e, q?: unknown) =>
    client.listContentBriefs(pidFromQuery(q))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.CREATE_CONTENT_BRIEF, (_e, req: unknown) =>
    client.createContentBrief(validateMarketingObject(req, "create content brief"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.LIST_CAMPAIGNS, (_e, q?: unknown) =>
    client.listCampaigns(pidFromQuery(q))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.CREATE_CAMPAIGN, (_e, req: unknown) =>
    client.createCampaign(validateMarketingObject(req, "create campaign"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.LIST_CALENDARS, (_e, q?: unknown) =>
    client.listCalendars(pidFromQuery(q))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.CREATE_CALENDAR, (_e, req: unknown) =>
    client.createCalendar(validateMarketingObject(req, "create calendar"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.LIST_ANALYTICS, (_e, q?: unknown) =>
    client.listAnalytics(pidFromQuery(q))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.CREATE_ANALYTICS, (_e, req: unknown) =>
    client.createAnalytics(validateMarketingObject(req, "create analytics"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.LIST_EXPERIMENTS, (_e, q?: unknown) =>
    client.listExperiments(pidFromQuery(q))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.CREATE_EXPERIMENT, (_e, req: unknown) =>
    client.createExperiment(validateMarketingObject(req, "create experiment"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.REVIEW_ARTIFACT, (_e, aid: unknown) =>
    client.reviewArtifact(validateMarketingId(aid, "artifact_id"))
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.EXPORT_ARTIFACT, (_e, aid: unknown, req: unknown) =>
    client.exportArtifact(
      validateMarketingId(aid, "artifact_id"),
      validateMarketingObject(req, "export marketing artifact")
    )
  );
  ipcMain.handle(MARKETING_AGENT_IPC_CHANNELS.CANCEL_TASK, (_e, tid: unknown) =>
    client.cancelTask(validateMarketingId(tid, "task_id"))
  );
}
