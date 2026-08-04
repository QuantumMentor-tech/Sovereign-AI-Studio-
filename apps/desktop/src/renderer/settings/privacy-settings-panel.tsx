import type { ReactElement } from 'react';
import { Stack, StatusBadge, Alert } from '@sovereign/design-system';

export function PrivacySettingsPanel(): ReactElement {
  return (
    <Stack gap={5}>
      <Alert intent="info">
        Privacy and security settings are controlled by the application architecture. These values cannot be changed from the interface.
      </Alert>

      <Stack gap={2}>
        <p style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-primary)' }}>
          Privacy status
        </p>
        <StatusBadge intent="available"      label="Local-only mode: Enabled" />
        <StatusBadge intent="offline"        label="Network features: Disabled" />
        <StatusBadge intent="offline"        label="Telemetry: Disabled" />
        <StatusBadge intent="offline"        label="External providers: Disabled" />
        <StatusBadge intent="not-configured" label="Credential storage: Not configured" />
        <StatusBadge intent="not-configured" label="Persistent settings: Not configured" />
        <StatusBadge intent="not-configured" label="Backend: Not connected" />
      </Stack>
    </Stack>
  );
}
