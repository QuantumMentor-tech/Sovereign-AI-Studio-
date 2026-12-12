import React, { useEffect, useState } from "react";
import { useExecution } from "./execution-context.js";
import { ExecutionRunList } from "./execution-run-list.js";
import { ExecutionRunHeader } from "./execution-run-header.js";
import { ExecutionProgress } from "./execution-progress.js";
import { ExecutionStepList } from "./execution-step-list.js";
import { ExecutionStepDetail } from "./execution-step-detail.js";
import { ExecutionOutputView } from "./execution-output-view.js";
import { ExecutionCheckpointPanel } from "./execution-checkpoint-panel.js";
import { ExecutionRecoveryPanel } from "./execution-recovery-panel.js";
import { ExecutionRollbackPanel } from "./execution-rollback-panel.js";
import "../styles/execution.css";

export function ExecutionConsole() {
  const {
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
    cancelRun,
    resumeRun,
    terminateRun,
    rollbackRun,
    approveCheckpoint,
    rejectCheckpoint,
    requestRevisionCheckpoint,
  } = useExecution();

  const [selectedStepId, setSelectedStepId] = useState<string | null>(null);

  useEffect(() => {
    void refreshRuns();
  }, [refreshRuns]);

  const selectedStep = steps.find((s) => s.execution_step_id === selectedStepId) ?? steps[0] ?? null;

  return (
    <div className="exec-console" data-testid="execution-console">
      <ExecutionRunList
        runs={runs}
        selectedRunId={selectedRun?.execution_run_id ?? null}
        onSelect={(id) => {
          setSelectedStepId(null);
          void selectRun(id);
        }}
      />
      <main className="exec-main">
        {error && (
          <div className="exec-error-banner" role="alert">
            {error}
          </div>
        )}
        {loading && <p className="exec-muted">Loading execution state...</p>}
        {!selectedRun ? (
          <p className="exec-muted">Select an execution run to inspect progress, outputs, and recovery.</p>
        ) : (
          <>
            <ExecutionRunHeader
              run={selectedRun}
              onCancel={() => void cancelRun(selectedRun.execution_run_id)}
              onTerminate={() => void terminateRun(selectedRun.execution_run_id)}
            />
            <ExecutionProgress run={selectedRun} />
            <ExecutionCheckpointPanel
              checkpoints={checkpoints}
              onApprove={(id, note) => void approveCheckpoint(id, note)}
              onReject={(id, note) => void rejectCheckpoint(id, note)}
              onRequestRevision={(id, note) => void requestRevisionCheckpoint(id, note)}
            />
            <ExecutionRecoveryPanel
              recovery={recoveryOptions}
              onResume={() => void resumeRun(selectedRun.execution_run_id)}
            />
            <div className="exec-grid">
              <ExecutionStepList
                steps={steps}
                selectedStepId={selectedStep?.execution_step_id ?? null}
                onSelectStep={setSelectedStepId}
              />
              <ExecutionStepDetail step={selectedStep} attempts={attempts} />
            </div>
            <ExecutionOutputView outputs={outputs} />
            <ExecutionRollbackPanel
              run={selectedRun}
              steps={steps}
              onRollback={(req) => void rollbackRun(req)}
            />
          </>
        )}
      </main>
    </div>
  );
}
