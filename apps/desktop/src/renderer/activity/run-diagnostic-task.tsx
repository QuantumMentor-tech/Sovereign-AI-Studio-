import { useState, type ReactElement } from 'react';
import { Button, Alert } from '@sovereign/design-system';
import { useJobApi } from '../jobs/job-api-context.js';
import type { JobSnapshot } from '../../shared/task-contracts.js';
import { useBackendStatus } from '../backend/backend-context.js';

interface RunDiagnosticTaskProps {
  readonly onJobSubmitted: (job: JobSnapshot) => void;
}

export function RunDiagnosticTask({ onJobSubmitted }: RunDiagnosticTaskProps): ReactElement {
  const { submitJob } = useJobApi();
  const { status } = useBackendStatus();
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [success, setSuccess] = useState<boolean | null>(null);

  const isReady = status.status === 'ready' || status.status === 'degraded';

  const handleRun = async (): Promise<void> => {
    if (submitting || !isReady) return;
    setSubmitting(true);
    setMessage(null);
    try {
      const job = await submitJob({
        task_type: 'diagnostics.backend-self-check',
        task_version: '1.0',
        parameters: {},
      });
      if (job !== null) {
        onJobSubmitted(job);
        setSuccess(true);
        setMessage('Backend self-check submitted successfully.');
      } else {
        setSuccess(false);
        setMessage('Failed to submit task. Backend may not be ready.');
      }
    } catch {
      setSuccess(false);
      setMessage('Failed to submit task.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--sov-space-3)' }}>
      <Button
        variant="primary"
        size="sm"
        onClick={() => { void handleRun(); }}
        disabled={!isReady || submitting}
        aria-busy={submitting ? 'true' : undefined}
        aria-label="Run backend self-check task"
      >
        {submitting ? 'Submitting…' : 'Run backend self-check'}
      </Button>
      {message !== null && (
        <Alert intent={success === true ? 'success' : 'warning'}>
          {message}
        </Alert>
      )}
    </div>
  );
}
