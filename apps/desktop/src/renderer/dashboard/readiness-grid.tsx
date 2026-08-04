import type { ReactElement } from 'react';
import { Card, StatusBadge, Stack } from '@sovereign/design-system';
import { READINESS_ITEMS, type ReadinessStatus } from './dashboard-readiness.js';

function intentForStatus(status: ReadinessStatus): 'available' | 'not-configured' | 'offline' | 'placeholder' {
  switch (status) {
    case 'ready':           return 'available';
    case 'not-configured':  return 'not-configured';
    case 'disabled':        return 'offline';
    case 'placeholder':     return 'placeholder';
  }
}

export function ReadinessGrid(): ReactElement {
  return (
    <div className="sov-readiness-grid">
      {READINESS_ITEMS.map((item) => (
        <Card key={item.id} variant="raised" padding="md">
          <Card.Body>
            <Stack gap={2}>
              <span style={{ fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-secondary)' }}>
                {item.label}
              </span>
              <StatusBadge intent={intentForStatus(item.status)} label={item.status === 'ready' ? 'Ready' : item.status === 'disabled' ? 'Disabled' : 'Not configured'} compact />
              <span style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)' }}>
                {item.description}
              </span>
            </Stack>
          </Card.Body>
        </Card>
      ))}
    </div>
  );
}
