/**
 * Electron-main IPC handlers for Model Benchmarking — Step 37.
 */
import type { IpcMainInvokeEvent } from 'electron';
import { BenchmarkIpcChannels } from '../../shared/benchmark-ipc-channels.js';
import { BackendBenchmarkClient } from './backend-benchmark-client.js';
import {
  validateBenchmarkId,
  validateBenchmarkListQuery,
  validateBenchmarkSuite,
  validateCompareRunIds,
} from './benchmark-validation.js';

type GetConfig = () => { port: number; token: string } | null;

export function registerBenchmarkIpc(ipcMain: Electron.IpcMain, getConfig: GetConfig): void {
  const client = () => {
    const c = getConfig();
    return c ? new BackendBenchmarkClient(c) : null;
  };
  const err = (msg: string) => ({ error: msg });

  ipcMain.handle(BenchmarkIpcChannels.LIST_SUITES, async () => {
    return client()?.listSuites().catch((e: Error) => err(e.message)) ?? err('unavailable');
  });

  ipcMain.handle(
    BenchmarkIpcChannels.START,
    async (_: IpcMainInvokeEvent, profileId: unknown, suite: unknown) => {
      const pid = validateBenchmarkId(profileId);
      if (!pid) return err('invalid_profile_id');
      const s = validateBenchmarkSuite(suite);
      if (!s) return err('invalid_benchmark_suite');
      return client()?.startBenchmark(pid, s).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    BenchmarkIpcChannels.LIST,
    async (_: IpcMainInvokeEvent, query: unknown) => {
      const validated = validateBenchmarkListQuery(query);
      if (!validated) return err('invalid_query');
      return client()?.listRuns(validated).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    BenchmarkIpcChannels.GET,
    async (_: IpcMainInvokeEvent, runId: unknown) => {
      const rid = validateBenchmarkId(runId);
      if (!rid) return err('invalid_run_id');
      return client()?.getRun(rid).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    BenchmarkIpcChannels.CANCEL,
    async (_: IpcMainInvokeEvent, runId: unknown) => {
      const rid = validateBenchmarkId(runId);
      if (!rid) return err('invalid_run_id');
      return client()?.cancelRun(rid).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    BenchmarkIpcChannels.GET_PROFILE_SUMMARY,
    async (_: IpcMainInvokeEvent, profileId: unknown) => {
      const pid = validateBenchmarkId(profileId);
      if (!pid) return err('invalid_profile_id');
      return client()?.getProfileSummary(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    BenchmarkIpcChannels.GET_CALIBRATIONS,
    async (_: IpcMainInvokeEvent, profileId: unknown) => {
      const pid = validateBenchmarkId(profileId);
      if (!pid) return err('invalid_profile_id');
      return client()?.getCalibrations(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    BenchmarkIpcChannels.REFRESH_ESTIMATE,
    async (_: IpcMainInvokeEvent, profileId: unknown) => {
      const pid = validateBenchmarkId(profileId);
      if (!pid) return err('invalid_profile_id');
      return client()?.refreshEstimate(pid).catch((e: Error) => err(e.message)) ?? err('unavailable');
    },
  );

  ipcMain.handle(
    BenchmarkIpcChannels.COMPARE,
    async (_: IpcMainInvokeEvent, runIds: unknown, allowVariantComparison: unknown = false) => {
      const ids = validateCompareRunIds(runIds);
      if (!ids) return err('invalid_run_ids');
      if (typeof allowVariantComparison !== 'boolean') return err('invalid_request');
      return (
        client()
          ?.compareRuns(ids, allowVariantComparison)
          .catch((e: Error) => err(e.message)) ?? err('unavailable')
      );
    },
  );
}
