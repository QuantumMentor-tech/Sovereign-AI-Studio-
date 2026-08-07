/**
 * Event stream status indicator — Step 23.
 */
import type { ReactElement } from 'react';
import type { EventStreamStatus } from '../../shared/job-event-contracts.js';

interface EventStreamStatusProps {
  readonly status: EventStreamStatus;
}

export function EventStreamStatusIndicator({ status }: EventStreamStatusProps): ReactElement {
  const label = {
    connecting: 'Connecting to live updates…',
    connected: 'Live updates active',
    degraded: 'Live updates degraded — using fallback refresh',
    disconnected: 'Live updates disconnected',
  }[status];

  const color = {
    connecting: 'var(--sov-color-text-tertiary)',
    connected: 'var(--sov-color-success-text)',
    degraded: 'var(--sov-color-warning-text)',
    disconnected: 'var(--sov-color-text-tertiary)',
  }[status];

  return (
    <span
      aria-live="polite"
      style={{ fontSize: 'var(--sov-font-size-100)', color }}
    >
      {label}
    </span>
  );
}
