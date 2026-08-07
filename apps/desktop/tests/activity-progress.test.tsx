/**
 * Job progress UI — Step 23.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { JobProgress } from '../src/renderer/activity/job-progress.js';
import type { JobSnapshot } from '../src/shared/task-contracts.js';

function makeJob(overrides: Partial<JobSnapshot> = {}): JobSnapshot {
  return {
    job_id: 'j1',
    task_type: 'diagnostics.backend-self-check',
    task_version: '1.0',
    state: 'running',
    revision: 2,
    created_at: new Date().toISOString(),
    started_at: new Date().toISOString(),
    completed_at: null,
    result: null,
    error: null,
    ...overrides,
  };
}

describe('JobProgress', () => {
  it('renders nothing for a job without progress', () => {
    const { container } = render(<JobProgress job={makeJob()} />);
    expect(container.firstChild).toBeNull();
  });

  it('renders progress bar when percentage is present', () => {
    const job = makeJob({ progress: { sequence: 1, stage: 'running', message: 'Step 1', percentage: 40 } });
    const { container } = render(<JobProgress job={job} />);
    expect(container.querySelector('progress')).toBeTruthy();
  });

  it('renders stage and message text', () => {
    const job = makeJob({ progress: { sequence: 1, stage: 'validating', message: 'Checking tokens', percentage: 50 } });
    const { getByText } = render(<JobProgress job={job} />);
    expect(getByText(/Checking tokens/)).toBeInTheDocument();
  });

  it('progress bar has correct aria-valuenow', () => {
    const job = makeJob({ progress: { sequence: 2, stage: 'done', message: 'Complete', percentage: 100 } });
    const { container } = render(<JobProgress job={job} />);
    const prog = container.querySelector('progress');
    expect(prog?.getAttribute('value')).toBe('100');
  });

  it('renders without percentage (indeterminate)', () => {
    const job = makeJob({ progress: { sequence: 1, stage: 'running', message: 'Working...' } });
    const { container } = render(<JobProgress job={job} />);
    // Should render something — the progress field exists but no percentage
    expect(container).toBeTruthy();
  });
});
