import type { ReactElement } from 'react';
import type { AppRuntimeInfo } from '../../shared/contracts/app-runtime-info.js';
import { WorkspaceOfflineIcon } from '../icons/navigation-icons.js';
import { BackendStatusSummary } from '../backend/backend-status-summary.js';
import { useBackendStatus } from '../backend/backend-context.js';

interface WorkspaceHeaderProps {
  readonly runtimeInfo: AppRuntimeInfo | null;
}

export function WorkspaceHeader({ runtimeInfo }: WorkspaceHeaderProps): ReactElement {
  return (
    <header
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '0 var(--space-6)',
        height: 'var(--header-height)',
        borderBottom: '1px solid var(--color-border)',
        background: 'var(--color-surface)',
        flexShrink: 0,
        gap: 'var(--space-4)',
        overflow: 'hidden',
      }}
    >
      {/* Workspace identity */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-2)', minWidth: 0 }}>
        <WorkspaceOfflineIcon aria-hidden="true" style={{ color: 'var(--color-text-muted)', flexShrink: 0 }} />
        <div style={{ minWidth: 0, overflow: 'hidden' }}>
          <div
            style={{
              fontSize: '0.875rem',
              fontWeight: 500,
              color: 'var(--color-text-primary)',
              whiteSpace: 'nowrap',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
            }}
          >
            Local Workspace
          </div>
          <div style={{ fontSize: '0.6875rem', color: 'var(--color-text-muted)' }}>
            Mode: Local only
          </div>
        </div>
      </div>

      {/* Status indicators */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 'var(--space-4)',
          flexShrink: 0,
          fontSize: '0.75rem',
          color: 'var(--color-text-muted)',
        }}
      >
        <BackendStatusSummary compact />
        {runtimeInfo !== null && (
          <span style={{ color: 'var(--color-success)', fontSize: '0.75rem' }}>
            v{runtimeInfo.appVersion}
          </span>
        )}
      </div>
    </header>
  );
}
