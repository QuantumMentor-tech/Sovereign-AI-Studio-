import React, { createContext, useCallback, useContext, useState } from "react";
import type {
  ExecutionAttemptRecord,
  ExecutionHumanCheckpointRecord,
  ExecutionRunRecord,
  ExecutionRunStepRecord,
  ExecutionStepOutputRecord,
  StartExecutionRequest,
} from "../../shared/execution-contracts.js";
import type { ExecutionRecoveryOptions } from "../../shared/recovery-contracts.js";
import type { RollbackRequest } from "../../shared/rollback-contracts.js";

export interface ExecutionContextValue {
  runs: ExecutionRunRecord[];
  selectedRun: ExecutionRunRecord | null;
  steps: ExecutionRunStepRecord[];
  attempts: ExecutionAttemptRecord[];
  outputs: ExecutionStepOutputRecord[];
  checkpoints: ExecutionHumanCheckpointRecord[];
  recoveryOptions: ExecutionRecoveryOptions | null;
  loading: boolean;
  error: string | null;
  refreshRuns: (planId?: string) => Promise<void>;
  selectRun: (executionRunId: string) => Promise<void>;
  startExecution: (req: StartExecutionRequest) => Promise<ExecutionRunRecord | null>;
  cancelRun: (executionRunId: string) => Promise<void>;
  resumeRun: (executionRunId: string) => Promise<void>;
  terminateRun: (executionRunId: string) => Promise<void>;
  rollbackRun: (req: RollbackRequest) => Promise<void>;
  approveCheckpoint: (checkpointId: string, note?: string) => Promise<void>;
  rejectCheckpoint: (checkpointId: string, note?: string) => Promise<void>;
  requestRevisionCheckpoint: (checkpointId: string, note?: string) => Promise<void>;
}

const ExecutionContext = createContext<ExecutionContextValue | null>(null);

export function ExecutionProvider({ children }: { children: React.ReactNode }) {
  const [runs, setRuns] = useState<ExecutionRunRecord[]>([]);
  const [selectedRun, setSelectedRun] = useState<ExecutionRunRecord | null>(null);
  const [steps, setSteps] = useState<ExecutionRunStepRecord[]>([]);
  const [attempts, setAttempts] = useState<ExecutionAttemptRecord[]>([]);
  const [outputs, setOutputs] = useState<ExecutionStepOutputRecord[]>([]);
  const [checkpoints, setCheckpoints] = useState<ExecutionHumanCheckpointRecord[]>([]);
  const [recoveryOptions, setRecoveryOptions] = useState<ExecutionRecoveryOptions | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const bridge = window.sovereign?.execution;

  const refreshRuns = useCallback(
    async (planId?: string) => {
      if (!bridge) return;
      setLoading(true);
      setError(null);
      const res = await bridge.list(planId);
      setLoading(false);
      if (!res.ok || !res.data) {
        setError(res.error ?? "Failed to load execution runs.");
        return;
      }
      setRuns(res.data.executions);
    },
    [bridge]
  );

  const selectRun = useCallback(
    async (executionRunId: string) => {
      if (!bridge) return;
      setLoading(true);
      setError(null);
      const [detailRes, stepsRes, outputsRes, recRes] = await Promise.all([
        bridge.get(executionRunId),
        bridge.listSteps(executionRunId),
        bridge.listOutputs(executionRunId),
        bridge.getRecoveryOptions(executionRunId),
      ]);
      setLoading(false);
      if (!detailRes.ok || !detailRes.data) {
        setError(detailRes.error ?? "Failed to load execution run.");
        return;
      }
      setSelectedRun(detailRes.data.execution_run);
      setCheckpoints(detailRes.data.human_checkpoints);
      if (stepsRes.ok && stepsRes.data) {
        setSteps(stepsRes.data.steps);
        setAttempts(stepsRes.data.attempts);
      }
      if (outputsRes.ok && outputsRes.data) {
        setOutputs(outputsRes.data.outputs);
      }
      if (recRes.ok && recRes.data) {
        setRecoveryOptions(recRes.data.recovery_options);
      }
    },
    [bridge]
  );

  const startExecution = useCallback(
    async (req: StartExecutionRequest): Promise<ExecutionRunRecord | null> => {
      if (!bridge) return null;
      setLoading(true);
      setError(null);
      const res = await bridge.start(req);
      setLoading(false);
      if (!res.ok || !res.data) {
        setError(res.error ?? "Failed to start execution.");
        return null;
      }
      await refreshRuns();
      await selectRun(res.data.execution_run.execution_run_id);
      return res.data.execution_run;
    },
    [bridge, refreshRuns, selectRun]
  );

  const cancelRun = useCallback(
    async (executionRunId: string) => {
      if (!bridge) return;
      const res = await bridge.cancel(executionRunId);
      if (!res.ok) {
        setError(res.error ?? "Cancel failed.");
        return;
      }
      await selectRun(executionRunId);
    },
    [bridge, selectRun]
  );

  const resumeRun = useCallback(
    async (executionRunId: string) => {
      if (!bridge) return;
      const res = await bridge.resume(executionRunId);
      if (!res.ok) {
        setError(res.error ?? "Resume failed.");
        return;
      }
      await selectRun(executionRunId);
    },
    [bridge, selectRun]
  );

  const terminateRun = useCallback(
    async (executionRunId: string) => {
      if (!bridge) return;
      const res = await bridge.terminate(executionRunId);
      if (!res.ok) {
        setError(res.error ?? "Terminate failed.");
        return;
      }
      await selectRun(executionRunId);
    },
    [bridge, selectRun]
  );

  const rollbackRun = useCallback(
    async (req: RollbackRequest) => {
      if (!bridge) return;
      const res = await bridge.rollback(req);
      if (!res.ok) {
        setError(res.error ?? "Rollback failed.");
        return;
      }
      await selectRun(req.execution_run_id);
    },
    [bridge, selectRun]
  );

  const approveCheckpoint = useCallback(
    async (checkpointId: string, note?: string) => {
      if (!bridge) return;
      const res = await bridge.approveCheckpoint(checkpointId, note);
      if (!res.ok || !res.data) {
        setError(res.error ?? "Approve checkpoint failed.");
        return;
      }
      await selectRun(res.data.execution_run.execution_run_id);
    },
    [bridge, selectRun]
  );

  const rejectCheckpoint = useCallback(
    async (checkpointId: string, note?: string) => {
      if (!bridge) return;
      const res = await bridge.rejectCheckpoint(checkpointId, note);
      if (!res.ok || !res.data) {
        setError(res.error ?? "Reject checkpoint failed.");
        return;
      }
      await selectRun(res.data.execution_run.execution_run_id);
    },
    [bridge, selectRun]
  );

  const requestRevisionCheckpoint = useCallback(
    async (checkpointId: string, note?: string) => {
      if (!bridge) return;
      const res = await bridge.requestRevisionCheckpoint(checkpointId, note);
      if (!res.ok || !res.data) {
        setError(res.error ?? "Request revision failed.");
        return;
      }
      await selectRun(res.data.execution_run.execution_run_id);
    },
    [bridge, selectRun]
  );

  return (
    <ExecutionContext.Provider
      value={{
        runs,
        selectedRun,
        steps,
        attempts,
        outputs,
        checkpoints,
        recoveryOptions,
        loading,
        error,
        refreshRuns,
        selectRun,
        startExecution,
        cancelRun,
        resumeRun,
        terminateRun,
        rollbackRun,
        approveCheckpoint,
        rejectCheckpoint,
        requestRevisionCheckpoint,
      }}
    >
      {children}
    </ExecutionContext.Provider>
  );
}

export function useExecution(): ExecutionContextValue {
  const ctx = useContext(ExecutionContext);
  if (!ctx) throw new Error("useExecution must be used inside ExecutionProvider.");
  return ctx;
}
