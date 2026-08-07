import type { ReactElement } from 'react';
import type { AppRuntimeInfo } from '../../shared/contracts/app-runtime-info.js';
import { Stack, Card, StatusBadge } from '@sovereign/design-system';
import { useBackendStatus } from '../backend/backend-context.js';
import { BackendRestartControl } from '../backend/backend-restart-control.js';
import { useHealth } from '../health/health-context.js';

interface SystemSettingsPanelProps {
  readonly runtimeInfo: AppRuntimeInfo | null;
}

function capabilityIntent(val: string | undefined): 'available' | 'not-configured' | 'offline' | 'placeholder' {
  switch (val) {
    case 'ready':          return 'available';
    case 'disabled':       return 'offline';
    case 'not-configured': return 'not-configured';
    default:               return 'placeholder';
  }
}

export function SystemSettingsPanel({ runtimeInfo }: SystemSettingsPanelProps): ReactElement {
  const { status } = useBackendStatus();
  const { health } = useHealth();

  // Derive database status from health components (safe — no path)
  const dbComp = health.components.find(c => c.name === 'database');

  const runtimeRows: Array<[string, string]> = runtimeInfo === null
    ? [['Status', 'Loading runtime information…']]
    : [
        ['Application',   `${runtimeInfo.appName} ${runtimeInfo.appVersion}`],
        ['Platform',      `${runtimeInfo.platform} (${runtimeInfo.arch})`],
        ['Electron',      runtimeInfo.electronVersion],
        ['Chromium',      runtimeInfo.chromiumVersion],
        ['Embedded Node', runtimeInfo.nodeVersion],
        ['Environment',   runtimeInfo.isDevelopment ? 'Development' : 'Production'],
      ];

  const caps = status.capabilities;

  return (
    <Stack gap={4}>
      {/* Runtime Information */}
      <Card variant="outlined" padding="md">
        <Card.Header>
          <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
            Runtime Information
          </h3>
        </Card.Header>
        <Card.Body>
          <Stack gap={3}>
            {runtimeRows.map(([label, value]) => (
              <div key={label} style={{ display: 'flex', justifyContent: 'space-between', gap: 'var(--sov-space-4)', fontSize: 'var(--sov-font-size-300)', flexWrap: 'wrap' }}>
                <span style={{ color: 'var(--sov-color-text-tertiary)', flexShrink: 0 }}>{label}</span>
                <span style={{ color: 'var(--sov-color-text-primary)', fontFamily: 'var(--sov-font-mono)', textAlign: 'right' }}>{value}</span>
              </div>
            ))}
          </Stack>
        </Card.Body>
      </Card>

      {/* Backend Service */}
      <Card variant="outlined" padding="md">
        <Card.Header>
          <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
            Backend Service
          </h3>
        </Card.Header>
        <Card.Body>
          <Stack gap={3}>
            <div style={{ display: 'flex', justifyContent: 'space-between', gap: 'var(--sov-space-4)', fontSize: 'var(--sov-font-size-300)', flexWrap: 'wrap' }}>
              <span style={{ color: 'var(--sov-color-text-tertiary)', flexShrink: 0 }}>Status</span>
              <span style={{ color: 'var(--sov-color-text-primary)', textAlign: 'right' }}>{status.status}</span>
            </div>
            {status.backendVersion !== null && (
              <div style={{ display: 'flex', justifyContent: 'space-between', gap: 'var(--sov-space-4)', fontSize: 'var(--sov-font-size-300)', flexWrap: 'wrap' }}>
                <span style={{ color: 'var(--sov-color-text-tertiary)', flexShrink: 0 }}>Backend version</span>
                <span style={{ color: 'var(--sov-color-text-primary)', fontFamily: 'var(--sov-font-mono)', textAlign: 'right' }}>{status.backendVersion}</span>
              </div>
            )}
            {status.apiProtocolVersion !== null && (
              <div style={{ display: 'flex', justifyContent: 'space-between', gap: 'var(--sov-space-4)', fontSize: 'var(--sov-font-size-300)', flexWrap: 'wrap' }}>
                <span style={{ color: 'var(--sov-color-text-tertiary)', flexShrink: 0 }}>API protocol</span>
                <span style={{ color: 'var(--sov-color-text-primary)', fontFamily: 'var(--sov-font-mono)', textAlign: 'right' }}>{status.apiProtocolVersion}</span>
              </div>
            )}
            {status.lastError !== null && (
              <div style={{ fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-warning-text)' }}>
                {status.lastError.message}
              </div>
            )}
          </Stack>
        </Card.Body>
      </Card>

      {/* Capabilities */}
      {caps !== null && (
        <Card variant="outlined" padding="md">
          <Card.Header>
            <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
              Capabilities
            </h3>
          </Card.Header>
          <Card.Body>
            <Stack gap={2}>
              {(Object.entries(caps) as Array<[string, string]>).map(([name, val]) => (
                <div key={name} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 'var(--sov-space-4)' }}>
                  <span style={{ fontSize: 'var(--sov-font-size-300)', color: 'var(--sov-color-text-secondary)', textTransform: 'capitalize' }}>{name}</span>
                  <StatusBadge intent={capabilityIntent(val)} label={val} compact />
                </div>
              ))}
            </Stack>
          </Card.Body>
        </Card>
      )}

      {/* Restart Control */}
      <BackendRestartControl />

      {/* Database Status */}
      <Card variant="outlined" padding="md">
        <Card.Header>
          <h3 style={{ margin: 0, fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-secondary)' }}>
            Local Database
          </h3>
        </Card.Header>
        <Card.Body>
          <Stack gap={2}>
            <div style={{ display: 'flex', justifyContent: 'space-between', gap: 'var(--sov-space-4)', fontSize: 'var(--sov-font-size-300)' }}>
              <span style={{ color: 'var(--sov-color-text-tertiary)' }}>Status</span>
              <span style={{ color: 'var(--sov-color-text-primary)' }}>
                {dbComp != null
                  ? dbComp.status === 'healthy' ? 'Ready'
                  : dbComp.status === 'not-configured' ? 'Not configured'
                  : dbComp.status === 'unavailable' ? 'Unavailable'
                  : 'Initializing'
                  : 'Not configured'}
              </span>
            </div>
            <p style={{ margin: 0, fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
              Data is stored locally. No data is transmitted to external servers.
            </p>
          </Stack>
        </Card.Body>
      </Card>
    </Stack>
  );
}
