/**
 * Job detail panel — Step 23 (updated from Step 22).
 * Added: progress display, cancel control.
 */
import type { ReactElement } from 'react';
import { Card, Stack } from '@sovereign/design-system';
import type { JobSnapshot } from '../../shared/task-contracts.js';
import { JobStatusBadge } from './job-status-badge.js';
import { JobProgress } from './job-progress.js';
import { JobCancelControl } from './job-cancel-control.js';

interface JobDetailPanelProps {
  readonly job: JobSnapshot;
  readonly onJobCancelled?: (job: JobSnapshot) => void;
}

export function JobDetailPanel({ job, onJobCancelled }: JobDetailPanelProps): ReactElement {
  return (
    <Card variant="outlined" padding="md">
      <Card.Header>
        <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
          Job Detail
        </h3>
      </Card.Header>
      <Card.Body>
        <Stack gap={2}>
          <Row label="Job ID" value={<code style={{ fontSize: 'var(--sov-font-size-100)', fontFamily: 'var(--sov-font-mono)' }}>{job.job_id}</code>} />
          <Row label="Task" value={job.task_type} />
          <Row label="Version" value={job.task_version} />
          <Row label="State" value={<JobStatusBadge state={job.state} />} />
          <Row label="Revision" value={String(job.revision)} />
          <Row label="Created" value={new Date(job.created_at).toLocaleTimeString()} />
          {job.started_at && <Row label="Started" value={new Date(job.started_at).toLocaleTimeString()} />}
          {job.completed_at && <Row label="Completed" value={new Date(job.completed_at).toLocaleTimeString()} />}
          {job.error && (
            <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-danger-text)', marginTop: 'var(--sov-space-2)' }}>
              {job.error.message}
            </div>
          )}
          <JobProgress job={job} />
          {job.result && (
            <div style={{ marginTop: 'var(--sov-space-2)' }}>
              <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)', marginBottom: 'var(--sov-space-1)' }}>Result</div>
              <pre style={{ fontSize: 'var(--sov-font-size-100)', background: 'var(--sov-color-surface-overlay)', padding: 'var(--sov-space-3)', borderRadius: 'var(--sov-radius-sm)', overflow: 'auto', maxHeight: '160px', margin: 0 }}>
                {JSON.stringify(job.result, null, 2)}
              </pre>
            </div>
          )}
          {onJobCancelled !== undefined && (
            <JobCancelControl job={job} onCancelled={onJobCancelled} />
          )}
          {onJobCancelled === undefined && (
            <JobCancelControl job={job} />
          )}
        </Stack>
      </Card.Body>
    </Card>
  );
}

function Row({ label, value }: { label: string; value: React.ReactNode }): ReactElement {
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', gap: 'var(--sov-space-4)', fontSize: 'var(--sov-font-size-200)' }}>
      <span style={{ color: 'var(--sov-color-text-tertiary)', flexShrink: 0 }}>{label}</span>
      <span style={{ color: 'var(--sov-color-text-primary)', textAlign: 'right' }}>{value}</span>
    </div>
  );
}
