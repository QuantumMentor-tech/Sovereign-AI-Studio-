import type { ReactElement } from 'react';
import { Card, StatusBadge, Stack } from '@sovereign/design-system';
import { READINESS_ITEMS, type ReadinessStatus } from './dashboard-readiness.js';
import { useBackendStatus } from '../backend/backend-context.js';
import type { BackendRendererStatus } from '../../shared/backend-contracts.js';

function intentForStatus(status: ReadinessStatus): 'available' | 'not-configured' | 'offline' | 'placeholder' {
  switch (status) {
    case 'ready':           return 'available';
    case 'not-configured':  return 'not-configured';
    case 'disabled':        return 'offline';
    case 'placeholder':     return 'placeholder';
  }
}

function backendStatusToReadiness(bs: BackendRendererStatus): ReadinessStatus {
  switch (bs) {
    case 'ready':     return 'ready';
    case 'degraded':  return 'ready'; // still running
    default:          return 'not-configured';
  }
}

function backendStatusLabel(bs: BackendRendererStatus): string {
  switch (bs) {
    case 'starting':    return 'Starting';
    case 'ready':       return 'Ready';
    case 'degraded':    return 'Degraded';
    case 'restarting':  return 'Restarting';
    case 'stopping':
    case 'stopped':     return 'Stopped';
    case 'failed':      return 'Failed';
    case 'unavailable': return 'Unavailable';
  }
}

export function ReadinessGrid(): ReactElement {
  const { status: backendStatus } = useBackendStatus();

  return (
    <div className="sov-readiness-grid">
      {READINESS_ITEMS.map((item) => {
        const effectiveStatus = item.isLiveBackend
          ? backendStatusToReadiness(backendStatus.status)
          : item.status;
        const label = item.isLiveBackend
          ? backendStatusLabel(backendStatus.status)
          : (effectiveStatus === 'ready' ? 'Ready' : effectiveStatus === 'disabled' ? 'Disabled' : 'Not configured');

        return (
          <Card key={item.id} variant="raised" padding="md">
            <Card.Body>
              <Stack gap={2}>
                <span style={{ fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-secondary)' }}>
                  {item.label}
                </span>
                <StatusBadge intent={intentForStatus(effectiveStatus)} label={label} compact />
                <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
                  {item.description}
                </span>
              </Stack>
            </Card.Body>
          </Card>
        );
      })}
    </div>
  );
}
