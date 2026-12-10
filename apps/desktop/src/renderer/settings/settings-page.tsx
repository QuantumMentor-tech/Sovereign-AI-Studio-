import type { ReactElement } from 'react';
import type { AppRuntimeInfo } from '../../shared/contracts/app-runtime-info.js';
import { Tabs } from '@sovereign/design-system';
import { GeneralSettingsPanel } from './general-settings-panel.js';
import { AccessibilitySettingsPanel } from './accessibility-settings-panel.js';
import { PrivacySettingsPanel } from './privacy-settings-panel.js';
import { SystemSettingsPanel } from './system-settings-panel.js';
import { BackupSettingsPanel } from './backup-settings-panel.js';
import { ExternalProvidersPanel } from './external-providers-panel.js';

interface SettingsPageProps {
  readonly runtimeInfo: AppRuntimeInfo | null;
}

export function SettingsPage({ runtimeInfo }: SettingsPageProps): ReactElement {
  return (
    <section aria-labelledby="settings-heading" className="sov-settings" data-sov-page="settings">
      <h2 id="settings-heading" style={{ margin: '0 0 var(--sov-space-6)', fontSize: 'var(--sov-font-size-600)', fontWeight: 'var(--sov-font-weight-bold)', color: 'var(--sov-color-text-primary)' }}>
        Settings
      </h2>

      <Tabs
        items={[
          {
            id: 'general',
            label: 'General',
            content: <GeneralSettingsPanel />,
          },
          {
            id: 'accessibility',
            label: 'Accessibility',
            content: <AccessibilitySettingsPanel />,
          },
          {
            id: 'privacy',
            label: 'Privacy & Security',
            content: <PrivacySettingsPanel />,
          },
          {
            id: 'system',
            label: 'System',
            content: <SystemSettingsPanel runtimeInfo={runtimeInfo} />,
          },
          {
            id: 'backup',
            label: 'Backup & Recovery',
            content: <BackupSettingsPanel />,
          },
          {
            id: 'external-providers',
            label: 'External Providers',
            content: <ExternalProvidersPanel />,
          },
        ]}
      />
    </section>
  );
}
