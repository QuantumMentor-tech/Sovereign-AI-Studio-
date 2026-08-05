/**
 * BackendStatusSummary — concise backend status display.
 * Used in workspace header (compact) and status bar.
 * No port, PID, token, or raw details.
 */
import type { ReactElement } from 'react';
import type { BackendRendererStatus } from '../../shared/backend-contracts.js';
import { useBackendStatus } from './backend-context.js';

interface BackendStatusSummaryProps {
  readonly compact?: boolean;
}

function statusLabel(s: BackendRendererStatus): string {
  switch (s) {
    case 'starting':    return 'Backend starting';
    case 'ready':       return 'Backend ready';
    case 'degraded':    return 'Backend degraded';
    case 'restarting':  return 'Backend restarting';
    case 'stopping':
    case 'stopped':     return 'Backend stopped';
    case 'failed':      return 'Backend failed';
    case 'unavailable': return 'Backend unavailable';
  }
}

function statusColor(s: BackendRendererStatus): string {
  switch (s) {
    case 'ready':       return 'var(--sov-color-success-text)';
    case 'degraded':    return 'var(--sov-color-warning-text)';
    case 'failed':
    case 'unavailable': return 'var(--sov-color-danger-text)';
    default:            return 'var(--sov-color-text-tertiary)';
  }
}

export function BackendStatusSummary({ compact = false }: BackendStatusSummaryProps): ReactElement {
  const { status } = useBackendStatus();
  const label = statusLabel(status.status);
  const color = statusColor(status.status);

  return (
    <span
      style={{ color, whiteSpace: 'nowrap', fontSize: compact ? '0.6875rem' : '0.75rem' }}
      aria-label={label}
    >
      {label}
    </span>
  );
}
