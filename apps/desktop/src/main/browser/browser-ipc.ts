import type { IpcMain } from "electron";

import { BROWSER_RESEARCH_IPC_CHANNELS } from "../../shared/browser-research-ipc-channels.js";
import type { CreateSourceSetRequest } from "../../shared/research-source-contracts.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendBrowserResearchClient } from "./backend-browser-client.js";
import {
  validateBrowserId,
  validateBrowserRevision,
  validateInspectUrlInput,
} from "./browser-validation.js";

export function registerBrowserResearchIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendBrowserResearchClient(getConfig);

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.BROWSER_INSPECT_URL, async (_evt, url: unknown) => {
    try {
      return await client.inspectUrl(validateInspectUrlInput(url));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid URL." };
    }
  });

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.BROWSER_LIST_SESSIONS, async (_evt, query?: unknown) => {
    const state =
      query && typeof query === "object" && typeof (query as { state?: unknown }).state === "string"
        ? (query as { state: string }).state
        : undefined;
    return client.listSessions(state);
  });

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.BROWSER_GET_SESSION, async (_evt, sessionId: unknown) => {
    try {
      return await client.getSession(validateBrowserId(sessionId, "sessionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sessionId." };
    }
  });

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.BROWSER_CANCEL_SESSION, async (_evt, sessionId: unknown) => {
    try {
      return await client.cancelSession(validateBrowserId(sessionId, "sessionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sessionId." };
    }
  });

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_CREATE_SOURCE_SET, async (_evt, req: unknown) => {
    if (!req || typeof req !== "object") {
      return { ok: false, error: "Invalid createSourceSet payload." };
    }
    const r = req as CreateSourceSetRequest;
    try {
      validateBrowserId(r.project_id, "project_id");
      if (typeof r.title !== "string" || !r.title.trim()) {
        return { ok: false, error: "Source set title is required." };
      }
      return await client.createSourceSet(r);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid createSourceSet payload." };
    }
  });

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_LIST_SOURCE_SETS, async (_evt, query?: unknown) => {
    const projectId =
      query && typeof query === "object" && typeof (query as { project_id?: unknown }).project_id === "string"
        ? (query as { project_id: string }).project_id
        : undefined;
    return client.listSourceSets(projectId);
  });

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_GET_SOURCE_SET, async (_evt, id: unknown) => {
    try {
      return await client.getSourceSet(validateBrowserId(id, "sourceSetId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sourceSetId." };
    }
  });

  ipcMain.handle(
    BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_ARCHIVE_SOURCE_SET,
    async (_evt, id: unknown, rev: unknown) => {
      try {
        return await client.archiveSourceSet(
          validateBrowserId(id, "sourceSetId"),
          validateBrowserRevision(rev)
        );
      } catch (err) {
        return { ok: false, error: err instanceof Error ? err.message : "Invalid archive arguments." };
      }
    }
  );

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_LIST_SOURCES, async (_evt, id: unknown) => {
    try {
      return await client.listSources(validateBrowserId(id, "sourceSetId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sourceSetId." };
    }
  });

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_GET_SOURCE, async (_evt, id: unknown) => {
    try {
      return await client.getSource(validateBrowserId(id, "sourceId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sourceId." };
    }
  });

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_LIST_EVIDENCE, async (_evt, id: unknown) => {
    try {
      return await client.listEvidence(validateBrowserId(id, "sourceId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sourceId." };
    }
  });

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_LIST_CITATIONS, async (_evt, id: unknown) => {
    try {
      return await client.listCitations(validateBrowserId(id, "sourceSetId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sourceSetId." };
    }
  });

  ipcMain.handle(BROWSER_RESEARCH_IPC_CHANNELS.RESEARCH_GET_COMPARISON, async (_evt, id: unknown) => {
    try {
      return await client.getComparison(validateBrowserId(id, "sourceSetId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sourceSetId." };
    }
  });
}
