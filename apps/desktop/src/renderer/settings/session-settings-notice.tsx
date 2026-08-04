import type { ReactElement } from 'react';
import { Alert } from '@sovereign/design-system';

export function SessionSettingsNotice(): ReactElement {
  return (
    <Alert intent="info">
      <strong>Session-only preferences.</strong> Changes apply immediately and last only for the current application session. Restarting the application resets preferences to defaults. Persistent settings are planned for a later phase.
    </Alert>
  );
}
