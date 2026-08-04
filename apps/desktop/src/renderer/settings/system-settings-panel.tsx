import type { ReactElement } from 'react';
import type { AppRuntimeInfo } from '../../shared/contracts/app-runtime-info.js';
import { Stack, Card } from '@sovereign/design-system';

interface SystemSettingsPanelProps {
  readonly runtimeInfo: AppRuntimeInfo | null;
}

export function SystemSettingsPanel({ runtimeInfo }: SystemSettingsPanelProps): ReactElement {
  const rows: Array<[string, string]> = runtimeInfo === null
    ? [['Status', 'Loading runtime information…']]
    : [
        ['Application',       `${runtimeInfo.appName} ${runtimeInfo.appVersion}`],
        ['Platform',          `${runtimeInfo.platform} (${runtimeInfo.arch})`],
        ['Electron',          runtimeInfo.electronVersion],
        ['Chromium',          runtimeInfo.chromiumVersion],
        ['Embedded Node',     runtimeInfo.nodeVersion],
        ['Environment',       runtimeInfo.isDevelopment ? 'Development' : 'Production'],
        ['Backend',           runtimeInfo.backendStatus],
      ];

  return (
    <Stack gap={4}>
      <Card variant="outlined" padding="md">
        <Card.Body>
          <Stack gap={3}>
            {rows.map(([label, value]) => (
              <div key={label} style={{ display: 'flex', justifyContent: 'space-between', gap: 'var(--sov-space-4)', fontSize: 'var(--sov-font-size-300)', flexWrap: 'wrap' }}>
                <span style={{ color: 'var(--sov-color-text-tertiary)', flexShrink: 0 }}>{label}</span>
                <span style={{ color: 'var(--sov-color-text-primary)', fontFamily: 'var(--sov-font-mono)', textAlign: 'right' }}>{value}</span>
              </div>
            ))}
          </Stack>
        </Card.Body>
      </Card>
    </Stack>
  );
}
