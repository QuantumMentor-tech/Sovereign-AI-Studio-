/**
 * ResetSessionPreferences — resets session preferences to defaults.
 * Reset confirmation is announced through a polite live region (not just visually).
 */
import { useState, type ReactElement } from 'react';
import { Button, Stack } from '@sovereign/design-system';
import { useSessionPreferences } from '../experience/session-preferences-context.js';
import { AccessibilityLiveRegion } from '../accessibility/accessibility-live-region.js';

export function ResetSessionPreferences(): ReactElement {
  const { resetSessionPreferences } = useSessionPreferences();
  const [statusMessage, setStatusMessage] = useState('');

  const handleReset = (): void => {
    resetSessionPreferences();
    setStatusMessage('Session preferences have been reset to defaults.');
    // Clear after 5 s so screen readers don't re-announce on revisit
    setTimeout(() => setStatusMessage(''), 5000);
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
        <Button
          variant="secondary"
          size="sm"
          onClick={handleReset}
          aria-describedby="reset-prefs-status"
        >
          Reset to defaults
        </Button>
      </div>

      {/* Polite live region for screen-reader confirmation */}
      <AccessibilityLiveRegion
        id="reset-prefs-status"
        message={statusMessage}
      />

      {/* Visual confirmation */}
      {statusMessage !== '' && (
        <p
          role="status"
          style={{
            fontSize: 'var(--sov-font-size-200)',
            color: 'var(--sov-color-success-text)',
            margin: 0,
            padding: 'var(--sov-space-2) var(--sov-space-3)',
            background: 'var(--sov-color-success-bg)',
            border: '1px solid var(--sov-color-success-border)',
            borderRadius: 'var(--sov-radius-sm)',
          }}
        >
          {statusMessage}
        </p>
      )}
    </Stack>
  );
}
