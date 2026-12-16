import type { IpcMain } from 'electron';

import { EVALUATION_IPC_CHANNELS } from '../../shared/evaluation-ipc-channels.js';
import type { BackendConnectionConfig } from '../security/provider-credential-lease-client.js';
import { BackendEvaluationClient } from './backend-evaluation-client.js';
import { chooseEvaluationReportExportPath } from './evaluation-export-dialog.js';
import { validateEvaluationId, validateEvaluationObject } from './evaluation-validation.js';

export function registerEvaluationIpc(
  ipcMain: IpcMain,
  getConfig: () => BackendConnectionConfig | null
): void {
  const client = new BackendEvaluationClient(getConfig);

  ipcMain.handle(EVALUATION_IPC_CHANNELS.LIST_SUITES, () => client.listSuites());
  ipcMain.handle(EVALUATION_IPC_CHANNELS.CREATE_SUITE, (_e, req: unknown) =>
    client.createSuite(validateEvaluationObject(req, 'create suite'))
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.LIST_CASES, (_e, q?: unknown) =>
    client.listCases(
      q && typeof q === 'object' ? (q as { suite_id?: string; expected_agent?: string; include_holdout?: boolean }) : undefined
    )
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.CREATE_CASE, (_e, req: unknown) =>
    client.createCase(validateEvaluationObject(req, 'create case'))
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.START_RUN, (_e, req: unknown) =>
    client.startRun(validateEvaluationObject(req, 'start run'))
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.LIST_RUNS, (_e, suiteId?: unknown) =>
    client.listRuns(typeof suiteId === 'string' ? validateEvaluationId(suiteId, 'suite_id') : undefined)
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.GET_RUN, (_e, runId: unknown) =>
    client.getRun(validateEvaluationId(runId, 'run_id'))
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.CANCEL_RUN, (_e, runId: unknown) =>
    client.cancelRun(validateEvaluationId(runId, 'run_id'))
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.GET_ROUTING_MATRIX, (_e, runId: unknown) =>
    client.getRoutingMatrix(validateEvaluationId(runId, 'run_id'))
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.GET_CAPABILITY_MATRIX, () =>
    client.getCapabilityMatrix()
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.LIST_FINDINGS, (_e, q?: unknown) =>
    client.listFindings(
      q && typeof q === 'object' ? (q as { run_id?: string; severity?: string; status?: string }) : undefined
    )
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.REVIEW_FINDING, (_e, findingId: unknown, req: unknown) =>
    client.reviewFinding(
      validateEvaluationId(findingId, 'finding_id'),
      validateEvaluationObject(req, 'review finding')
    )
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.WAIVE_FINDING, (_e, findingId: unknown, req: unknown) =>
    client.waiveFinding(
      validateEvaluationId(findingId, 'finding_id'),
      validateEvaluationObject(req, 'waive finding')
    )
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.LIST_GATES, (_e, runId?: unknown) =>
    client.listGates(typeof runId === 'string' ? validateEvaluationId(runId, 'run_id') : undefined)
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.LIST_COMPARISONS, (_e, suiteId?: unknown) =>
    client.listComparisons(typeof suiteId === 'string' ? validateEvaluationId(suiteId, 'suite_id') : undefined)
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.CREATE_COMPARISON, (_e, req: unknown) =>
    client.createComparison(validateEvaluationObject(req, 'create comparison'))
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.GET_REPORT, (_e, runId: unknown) =>
    client.getReport(validateEvaluationId(runId, 'run_id'))
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.EXPORT_REPORT, async (_e, runId: unknown, outputPath?: unknown) => {
    const id = validateEvaluationId(runId, 'run_id');
    const resolved =
      typeof outputPath === 'string' && outputPath.trim().length > 0
        ? outputPath
        : await chooseEvaluationReportExportPath(id);
    if (!resolved) {
      return { ok: false, error: 'Export cancelled by user.' };
    }
    return client.exportReport(id, resolved);
  });
  ipcMain.handle(EVALUATION_IPC_CHANNELS.GET_MVP_READINESS, () =>
    client.getMvpReadiness()
  );
  ipcMain.handle(EVALUATION_IPC_CHANNELS.ASSESS_MVP, (_e, req?: unknown) =>
    client.assessMvp(req && typeof req === 'object' ? (req as Record<string, unknown>) : {})
  );
}
