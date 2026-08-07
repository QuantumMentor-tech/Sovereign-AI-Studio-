/**
 * Job progress display — Step 23.
 * Semantic progress element. Accessible. Percentage only when available.
 */
import type { ReactElement } from 'react';
import type { JobSnapshot } from '../../shared/task-contracts.js';
import { getProgressPercentage, getProgressStage, getProgressMessage } from '../jobs/job-progress-utils.js';

interface JobProgressProps {
  readonly job: JobSnapshot;
}

export function JobProgress({ job }: JobProgressProps): ReactElement | null {
  if (!job.progress) return null;

  const pct = getProgressPercentage(job);
  const stage = getProgressStage(job);
  const message = getProgressMessage(job);

  return (
    <div style={{ marginTop: 'var(--sov-space-2)' }}>
      {pct !== null ? (
        <progress
          value={pct}
          max={100}
          aria-label={`Progress: ${pct}%${stage ? `, ${stage}` : ''}`}
          style={{ width: '100%', height: '6px' }}
        />
      ) : (
        <progress
          aria-label={`In progress${stage ? `: ${stage}` : ''}`}
          style={{ width: '100%', height: '6px' }}
        />
      )}
      <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
        {stage && <span>{stage}</span>}
        {pct !== null && <span>{pct}%</span>}
      </div>
      {message && (
        <p style={{ margin: '2px 0 0', fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
          {message}
        </p>
      )}
    </div>
  );
}
