/**
 * Job cancel control — Step 23.
 * Accessible. Correct states. No progress percentages from renderer.
 */
import { useState, type ReactElement } from 'react';
import { Button } from '@sovereign/design-system';
import type { JobSnapshot } from '../../shared/task-contracts.js';
import { CANCELLABLE_JOB_STATES } from '../../shared/task-contracts.js';

interface JobCancelControlProps {
  readonly job: JobSnapshot;
  readonly onCancelled?: (job: JobSnapshot) => void;
}

export function JobCancelControl({ job, onCancelled }: JobCancelControlProps): ReactElement | null {
  const [cancelling, setCancelling] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!CANCELLABLE_JOB_STATES.has(job.state)) return null;

  const handleCancel = async (): Promise<void> => {
    if (cancelling) return;
    setCancelling(true);
    setError(null);
    try {
      const result = await window.sovereign?.jobs?.cancel(job.job_id);
      if (result && onCancelled) onCancelled(result as JobSnapshot);
    } catch (err) {
      setError('Could not cancel job. It may have already completed.');
    } finally {
      setCancelling(false);
    }
  };

  return (
    <div>
      <Button
        variant="ghost"
        size="sm"
        onClick={() => { void handleCancel(); }}
        disabled={cancelling || job.state === 'cancelling'}
        aria-busy={cancelling ? 'true' : undefined}
        aria-label={`Cancel job ${job.job_id}`}
      >
        {job.state === 'cancelling' ? 'Cancelling…' : cancelling ? 'Cancelling…' : 'Cancel'}
      </Button>
      {error && (
        <p role="alert" style={{ fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-warning-text)', margin: 'var(--sov-space-1) 0 0' }}>
          {error}
        </p>
      )}
    </div>
  );
}
