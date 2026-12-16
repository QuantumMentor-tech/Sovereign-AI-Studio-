import { dialog, type IpcMain } from "electron";

import { KNOWLEDGE_IPC_CHANNELS } from "../../shared/knowledge-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendKnowledgeClient } from "./backend-knowledge-client.js";
import { saveSovKnowledgeArchive } from "./knowledge-export-dialog.js";
import { LocalSourceTokenStore } from "./knowledge-source-dialog.js";
import { validateKnowledgeId, validateKnowledgeObject } from "./knowledge-validation.js";

export function registerKnowledgeIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendKnowledgeClient(getConfig);
  const tokenStore = new LocalSourceTokenStore();

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.LIST_COLLECTIONS, async (_evt, query: unknown) => {
    const q = query && typeof query === "object" ? (query as Record<string, string | undefined>) : undefined;
    return client.listCollections(q);
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.CREATE_COLLECTION, async (_evt, req: unknown) => {
    try {
      return await client.createCollection(validateKnowledgeObject(req, "collection"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid collection request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.GET_COLLECTION, async (_evt, collectionId: unknown) => {
    try {
      return await client.getCollection(validateKnowledgeId(collectionId, "collectionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid collectionId." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.UPDATE_COLLECTION, async (_evt, collectionId: unknown, req: unknown) => {
    try {
      return await client.updateCollection(
        validateKnowledgeId(collectionId, "collectionId"),
        validateKnowledgeObject(req, "update collection")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid update request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.ARCHIVE_COLLECTION, async (_evt, collectionId: unknown) => {
    try {
      return await client.archiveCollection(validateKnowledgeId(collectionId, "collectionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid archive request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.RESTORE_COLLECTION, async (_evt, collectionId: unknown) => {
    try {
      return await client.restoreCollection(validateKnowledgeId(collectionId, "collectionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid restore request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.DELETE_COLLECTION, async (_evt, collectionId: unknown, req: unknown) => {
    try {
      const body = validateKnowledgeObject(req, "delete collection");
      return await client.deleteCollection(validateKnowledgeId(collectionId, "collectionId"), Boolean(body.confirm));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid delete request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.SELECT_LOCAL_SOURCE, async () => {
    try {
      const tok = await tokenStore.selectLocalSource(dialog);
      return { ok: true, data: tok };
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "File selection failed." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.REGISTER_SOURCE, async (_evt, collectionId: unknown, req: unknown) => {
    try {
      const cid = validateKnowledgeId(collectionId, "collectionId");
      const body = validateKnowledgeObject(req, "register source");
      if (typeof body.selection_token === "string" && body.selection_token.trim()) {
        const consumed = await tokenStore.consumeToken(body.selection_token.trim());
        body.safe_name = consumed.safeFilename;
        body.declared_format = consumed.detectedFormat;
        body.content_base64 = consumed.contentBase64;
        body.source_ref_token = body.selection_token;
        delete body.selection_token;
      }
      return await client.registerSource(cid, body);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid register source request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.LIST_SOURCES, async (_evt, collectionId: unknown, query: unknown) => {
    try {
      const status = query && typeof query === "object" && "status" in query ? String((query as { status: unknown }).status) : undefined;
      return await client.listSources(validateKnowledgeId(collectionId, "collectionId"), status);
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid list sources request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.GET_SOURCE, async (_evt, sourceId: unknown) => {
    try {
      return await client.getSource(validateKnowledgeId(sourceId, "sourceId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sourceId." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.VALIDATE_SOURCE, async (_evt, sourceId: unknown, req: unknown) => {
    try {
      return await client.validateSource(
        validateKnowledgeId(sourceId, "sourceId"),
        validateKnowledgeObject(req, "validate source")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid validate request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.INGEST_SOURCE, async (_evt, sourceId: unknown, req: unknown) => {
    try {
      return await client.ingestSource(
        validateKnowledgeId(sourceId, "sourceId"),
        validateKnowledgeObject(req, "ingest source")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid ingest request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.REINGEST_SOURCE, async (_evt, sourceId: unknown, req: unknown) => {
    try {
      return await client.reingestSource(
        validateKnowledgeId(sourceId, "sourceId"),
        validateKnowledgeObject(req, "reingest source")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid reingest request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.REMOVE_SOURCE, async (_evt, sourceId: unknown) => {
    try {
      return await client.removeSource(validateKnowledgeId(sourceId, "sourceId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid remove source request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.LIST_REVISIONS, async (_evt, sourceId: unknown) => {
    try {
      return await client.listRevisions(validateKnowledgeId(sourceId, "sourceId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid sourceId." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.GET_REVISION, async (_evt, revisionId: unknown) => {
    try {
      return await client.getRevision(validateKnowledgeId(revisionId, "revisionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid revisionId." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.LIST_SECTIONS, async (_evt, revisionId: unknown) => {
    try {
      return await client.listSections(validateKnowledgeId(revisionId, "revisionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid revisionId." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.LIST_TABLES, async (_evt, revisionId: unknown) => {
    try {
      return await client.listTables(validateKnowledgeId(revisionId, "revisionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid revisionId." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.LIST_INGESTION_JOBS, async (_evt, query: unknown) => {
    const q = query && typeof query === "object" ? (query as Record<string, string | undefined>) : undefined;
    return client.listIngestionJobs(q);
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.GET_INGESTION_JOB, async (_evt, jobId: unknown) => {
    try {
      return await client.getIngestionJob(validateKnowledgeId(jobId, "jobId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid jobId." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.CANCEL_INGESTION, async (_evt, jobId: unknown) => {
    try {
      return await client.cancelIngestion(validateKnowledgeId(jobId, "jobId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid cancel request." };
    }
  });

  ipcMain.handle(KNOWLEDGE_IPC_CHANNELS.EXPORT_COLLECTION, async (_evt, collectionId: unknown, req: unknown) => {
    try {
      const cid = validateKnowledgeId(collectionId, "collectionId");
      const res = await client.exportCollection(cid);
      if (!res.ok || !res.data) return res;
      const body = req && typeof req === "object" ? (req as { use_dialog?: boolean; collection_name?: string }) : {};
      if (body.use_dialog) {
        const saved = await saveSovKnowledgeArchive(
          dialog,
          body.collection_name || cid,
          res.data.archive_base64
        );
        return { ok: true, data: { ...res.data, ...saved } };
      }
      return res;
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Export failed." };
    }
  });
}
