import type { ReactElement } from 'react';
import type { AppRuntimeInfo } from '../../shared/contracts/app-runtime-info.js';
import { Card, Stack } from '@sovereign/design-system';
import { useBackendStatus } from '../backend/backend-context.js';

interface RuntimeSummaryProps {
  readonly runtimeInfo: AppRuntimeInfo | null;
}

export function RuntimeSummary({ runtimeInfo }: RuntimeSummaryProps): ReactElement | null {
  const { status: backendStatus } = useBackendStatus();
  if (runtimeInfo === null) return null;

  const rows: Array<[string, string]> = [
    ['Version',           runtimeInfo.appVersion],
    ['Platform',          `${runtimeInfo.platform} (${runtimeInfo.arch})`],
    ['Electron',          runtimeInfo.electronVersion],
    ['Chromium',          runtimeInfo.chromiumVersion],
    ['Node (embedded)',   runtimeInfo.nodeVersion],
    ['Mode',              runtimeInfo.isDevelopment ? 'Development' : 'Production'],
    ['Backend',           backendStatus.status + (backendStatus.backendVersion ? ` v${backendStatus.backendVersion}` : '')],
  ];

  return (
    <Card variant="raised" padding="md">
      <Card.Header>
        <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
          Runtime Information
        </h3>
      </Card.Header>
      <Card.Body>
        <Stack gap={2}>
          {rows.map(([label, value]) => (
            <div key={label} style={{ display: 'flex', justifyContent: 'space-between', gap: 'var(--sov-space-4)', fontSize: 'var(--sov-font-size-200)' }}>
              <span style={{ color: 'var(--sov-color-text-tertiary)' }}>{label}</span>
              <span style={{ color: 'var(--sov-color-text-primary)', fontFamily: 'var(--sov-font-mono)', textAlign: 'right' }}>{value}</span>
            </div>
          ))}
        </Stack>
      </Card.Body>
    </Card>
  );
}
