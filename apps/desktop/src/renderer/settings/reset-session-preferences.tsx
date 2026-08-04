import { useState, type ReactElement } from 'react';
import { Button, Alert, Stack } from '@sovereign/design-system';
import { useSessionPreferences } from '../experience/session-preferences-context.js';

export function ResetSessionPreferences(): ReactElement {
  const { resetSessionPreferences } = useSessionPreferences();
  const [confirmed, setConfirmed] = useState(false);

  const handleReset = (): void => {
    resetSessionPreferences();
    setConfirmed(true);
    setTimeout(() => setConfirmed(false), 3000);
  };

  return (
    <Stack gap={3}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--sov-space-4)', flexWrap: 'wrap' }}>
        <div>
          <div style={{ fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-primary)' }}>
            Reset session preferences
          </div>
          <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-tertiary)', marginTop: 'var(--sov-space-1)' }}>
            Restore density, motion, and runtime-detail visibility to defaults.
          </div>
        </div>
        <Button variant="secondary" size="sm" onClick={handleReset}>
          Reset to defaults
        </Button>
      </div>
      {confirmed && (
        <Alert intent="success">
          Session preferences have been reset to defaults.
        </Alert>
      )}
    </Stack>
  );
}
