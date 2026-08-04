import type { ReactElement } from 'react';
import { Card, Stack, StatusBadge } from '@sovereign/design-system';

export function PrivacySummary(): ReactElement {
  return (
    <Card variant="raised" padding="md">
      <Card.Header>
        <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
          Privacy Status
        </h3>
      </Card.Header>
      <Card.Body>
        <Stack gap={2}>
          <StatusBadge intent="available" label="Local-only mode: Enabled" />
          <StatusBadge intent="offline"   label="Network features: Disabled" />
          <StatusBadge intent="offline"   label="Telemetry: Disabled" />
          <StatusBadge intent="offline"   label="External providers: Disabled" />
          <StatusBadge intent="not-configured" label="Backend: Not configured" />
          <StatusBadge intent="not-configured" label="Settings: Session-only (not stored)" />
        </Stack>
      </Card.Body>
    </Card>
  );
}
