import type { ReactElement } from 'react';
import type { JobState } from '../../shared/task-contracts.js';
import { jobStateLabel, jobStateColor } from '../jobs/job-state-utils.js';

interface JobStatusBadgeProps {
  readonly state: JobState;
}

export function JobStatusBadge({ state }: JobStatusBadgeProps): ReactElement {
  return (
    <span
      style={{
        color: jobStateColor(state),
        fontWeight: 'var(--sov-font-weight-medium)',
        fontSize: 'var(--sov-font-size-200)',
      }}
      aria-label={`Job state: ${jobStateLabel(state)}`}
    >
      {jobStateLabel(state)}
    </span>
  );
}
