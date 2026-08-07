import type { ReactElement } from 'react';
import { Card, Stack } from '@sovereign/design-system';
import type { JobSnapshot } from '../../shared/task-contracts.js';
import { JobStatusBadge } from './job-status-badge.js';

interface RecentJobsPanelProps {
  readonly jobs: readonly JobSnapshot[];
  readonly selectedJobId: string | null;
  readonly onSelectJob: (jobId: string) => void;
  readonly onJobCancelled?: (job: JobSnapshot) => void;
}

export function RecentJobsPanel({ jobs, selectedJobId, onSelectJob, onJobCancelled: _onJobCancelled }: RecentJobsPanelProps): ReactElement {
  if (jobs.length === 0) {
    return (
      <Card variant="outlined" padding="md">
        <Card.Body>
          <p style={{ color: 'var(--sov-color-text-tertiary)', fontSize: 'var(--sov-font-size-300)', margin: 0 }}>
            No local jobs have been submitted in this backend session.
          </p>
        </Card.Body>
      </Card>
    );
  }

  return (
    <Card variant="outlined" padding="md">
      <Card.Header>
        <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
          Recent Jobs ({jobs.length})
        </h3>
      </Card.Header>
      <Card.Body>
        <Stack gap={2}>
          {jobs.map((job) => (
            <button
              key={job.job_id}
              onClick={() => onSelectJob(job.job_id)}
              aria-pressed={selectedJobId === job.job_id}
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                gap: 'var(--sov-space-4)',
                padding: 'var(--sov-space-2) var(--sov-space-3)',
                background: selectedJobId === job.job_id ? 'var(--sov-color-surface-raised)' : 'transparent',
                border: '1px solid transparent',
                borderColor: selectedJobId === job.job_id ? 'var(--sov-color-border-default)' : 'transparent',
                borderRadius: 'var(--sov-radius-sm)',
                cursor: 'pointer',
                width: '100%',
                textAlign: 'left',
              }}
            >
              <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}>
                {job.task_type}
              </span>
              <JobStatusBadge state={job.state} />
            </button>
          ))}
        </Stack>
      </Card.Body>
    </Card>
  );
}
