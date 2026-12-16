import type { IpcMain } from "electron";

import { RETRIEVAL_IPC_CHANNELS } from "../../shared/retrieval-ipc-channels.js";
import type { BackendConnectionConfig } from "../security/provider-credential-lease-client.js";
import { BackendRetrievalClient } from "./backend-retrieval-client.js";
import { validateRetrievalId, validateRetrievalObject } from "./retrieval-validation.js";

export function registerRetrievalIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendRetrievalClient(getConfig);

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.LIST_CHUNKING_PROFILES, () => client.listChunkingProfiles());
  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.LIST_EMBEDDING_MODELS, () => client.listEmbeddingModels());

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.VALIDATE_EMBEDDING_MODEL, async (_evt, modelId: unknown) => {
    try {
      return await client.validateEmbeddingModel(validateRetrievalId(modelId, "modelId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid modelId." };
    }
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.LIST_EMBEDDING_PROFILES, () => client.listEmbeddingProfiles());

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.CREATE_EMBEDDING_PROFILE, async (_evt, req: unknown) => {
    try {
      return await client.createEmbeddingProfile(validateRetrievalObject(req, "embedding profile"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid embedding profile request." };
    }
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.UPDATE_EMBEDDING_PROFILE, async (_evt, profileId: unknown, req: unknown) => {
    try {
      return await client.updateEmbeddingProfile(
        validateRetrievalId(profileId, "profileId"),
        validateRetrievalObject(req, "update profile")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid update profile request." };
    }
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.GET_COLLECTION_INDEX_STATE, async (_evt, collectionId: unknown) => {
    try {
      return await client.getCollectionIndexState(validateRetrievalId(collectionId, "collectionId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid collectionId." };
    }
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.INDEX_COLLECTION, async (_evt, collectionId: unknown, req: unknown) => {
    try {
      return await client.indexCollection(
        validateRetrievalId(collectionId, "collectionId"),
        validateRetrievalObject(req ?? {}, "index collection")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid index request." };
    }
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.REBUILD_COLLECTION, async (_evt, collectionId: unknown, req: unknown) => {
    try {
      return await client.rebuildCollection(
        validateRetrievalId(collectionId, "collectionId"),
        validateRetrievalObject(req ?? {}, "rebuild collection")
      );
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid rebuild request." };
    }
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.LIST_INDEX_JOBS, async (_evt, query: unknown) => {
    const cid = query && typeof query === "object" && "collection_id" in query ? String((query as { collection_id: unknown }).collection_id) : undefined;
    return client.listIndexJobs(cid);
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.GET_INDEX_JOB, async (_evt, jobId: unknown) => {
    try {
      return await client.getIndexJob(validateRetrievalId(jobId, "jobId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid jobId." };
    }
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.CANCEL_INDEX_JOB, async (_evt, jobId: unknown) => {
    try {
      return await client.cancelIndexJob(validateRetrievalId(jobId, "jobId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid cancel request." };
    }
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.SEARCH, async (_evt, req: unknown) => {
    try {
      return await client.search(validateRetrievalObject(req, "search"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid search request." };
    }
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.LIST_HYBRID_PROFILES, () => client.listHybridProfiles());

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.LIST_BENCHMARKS, async (_evt, query: unknown) => {
    const cid = query && typeof query === "object" && "collection_id" in query ? String((query as { collection_id: unknown }).collection_id) : undefined;
    return client.listBenchmarks(cid);
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.RUN_BENCHMARK, async (_evt, req: unknown) => {
    try {
      return await client.runBenchmark(validateRetrievalObject(req, "benchmark"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid benchmark request." };
    }
  });

  ipcMain.handle(RETRIEVAL_IPC_CHANNELS.GET_BENCHMARK, async (_evt, benchmarkId: unknown) => {
    try {
      return await client.getBenchmark(validateRetrievalId(benchmarkId, "benchmarkId"));
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : "Invalid benchmarkId." };
    }
  });
}
