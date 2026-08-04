import type { ReactElement } from 'react';
import { Stack, FormField, Select, Alert, StatusBadge } from '@sovereign/design-system';
import { useSessionPreferences } from '../experience/session-preferences-context.js';

export function AccessibilitySettingsPanel(): ReactElement {
  const { motionPreference, setMotionPreference } = useSessionPreferences();

  return (
    <Stack gap={6}>
      <FormField
        label="Motion preference"
        description="Controls whether nonessential animations and transitions are minimized."
      >
        <Select
          options={[
            { value: 'system', label: 'System default' },
            { value: 'reduced', label: 'Reduced motion' },
          ]}
          value={motionPreference}
          onChange={(e) => setMotionPreference(e.target.value as 'system' | 'reduced')}
        />
      </FormField>

      <Stack gap={2}>
        <p style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-medium)', color: 'var(--sov-color-text-primary)' }}>
          Accessibility controls
        </p>
        <StatusBadge intent="available" label="Focus indicators: Enabled (not user-disableable)" />
        <StatusBadge intent="available" label="Keyboard navigation: Supported" />
        <StatusBadge intent="available" label="Dark theme: Active" />
      </Stack>

      <Alert intent="info">
        Focus indicators remain enabled at all times and cannot be disabled. Full accessibility hardening is planned for Phase 3 Step 18.
      </Alert>
    </Stack>
  );
}
