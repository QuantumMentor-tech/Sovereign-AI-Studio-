/**
 * JobCancelControl — Step 23.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, fireEvent, waitFor } from '@testing-library/react';
import { JobCancelControl } from '../src/renderer/activity/job-cancel-control.js';
import type { JobSnapshot } from '../src/shared/task-contracts.js';

function makeJob(state: JobSnapshot['state']): JobSnapshot {
  return {
    job_id: 'j1',
    task_type: 'diagnostics.backend-self-check',
    task_version: '1.0',
    state,
    revision: 1,
    created_at: new Date().toISOString(),
    started_at: null,
    completed_at: null,
    result: null,
    error: null,
  };
}

describe('JobCancelControl', () => {
  it('renders Cancel button for running job', () => {
    const { getByRole } = render(<JobCancelControl job={makeJob('running')} />);
    expect(getByRole('button', { name: /cancel/i })).toBeInTheDocument();
  });

  it('renders Cancel button for queued job', () => {
    const { getByRole } = render(<JobCancelControl job={makeJob('queued')} />);
    expect(getByRole('button', { name: /cancel/i })).toBeInTheDocument();
  });

  it('returns null for succeeded job', () => {
    const { container } = render(<JobCancelControl job={makeJob('succeeded')} />);
    expect(container.firstChild).toBeNull();
  });

  it('returns null for failed job', () => {
    const { container } = render(<JobCancelControl job={makeJob('failed')} />);
    expect(container.firstChild).toBeNull();
  });

  it('shows Cancelling label for cancelling state', () => {
    const { getByRole } = render(<JobCancelControl job={makeJob('cancelling')} />);
    const btn = getByRole('button');
    expect(btn.textContent).toMatch(/cancelling/i);
    expect(btn).toBeDisabled();
  });

  it('calls cancel on click and invokes onCancelled', async () => {
    const cancelledSnap = { ...makeJob('cancelling'), revision: 2 };
    const cancel = vi.fn(() => Promise.resolve(cancelledSnap));
    Object.defineProperty(window, 'sovereign', {
      configurable: true,
      value: {
        ...window.sovereign,
        jobs: { ...window.sovereign?.jobs, cancel },
      },
    });

    const onCancelled = vi.fn();
    const { getByRole } = render(
      <JobCancelControl job={makeJob('running')} onCancelled={onCancelled} />
    );

    fireEvent.click(getByRole('button'));
    await waitFor(() => expect(onCancelled).toHaveBeenCalledWith(cancelledSnap));
  });

  it('shows error message when cancel fails', async () => {
    const cancel = vi.fn(() => Promise.reject(new Error('fail')));
    Object.defineProperty(window, 'sovereign', {
      configurable: true,
      value: {
        ...window.sovereign,
        jobs: { ...window.sovereign?.jobs, cancel },
      },
    });

    const { getByRole, findByRole } = render(<JobCancelControl job={makeJob('running')} />);
    fireEvent.click(getByRole('button'));
    const alert = await findByRole('alert');
    expect(alert.textContent).toContain('Could not cancel');
  });
});
