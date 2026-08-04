import type { ReactElement } from 'react';
import { Stack, FormField, Select, Switch, Divider } from '@sovereign/design-system';
import { useSessionPreferences } from '../experience/session-preferences-context.js';
import { SessionSettingsNotice } from './session-settings-notice.js';
import { ResetSessionPreferences } from './reset-session-preferences.js';

export function GeneralSettingsPanel(): ReactElement {
  const {
    interfaceDensity, setInterfaceDensity,
    showRuntimeDetails, setShowRuntimeDetails,
  } = useSessionPreferences();

  return (
    <Stack gap={6}>
      <SessionSettingsNotice />

      <FormField label="Interface Density" description="Controls spacing throughout the application.">
        <Select
          options={[
            { value: 'comfortable', label: 'Comfortable (default)' },
            { value: 'compact', label: 'Compact' },
          ]}
          value={interfaceDensity}
          onChange={(e) => setInterfaceDensity(e.target.value as 'comfortable' | 'compact')}
        />
      </FormField>

      <Switch
        label="Show runtime information"
        description="Display Electron, Chromium, and embedded Node version details on the Dashboard."
        checked={showRuntimeDetails}
        onChange={(e) => setShowRuntimeDetails(e.target.checked)}
      />

      <Divider />
      <ResetSessionPreferences />
    </Stack>
  );
}
