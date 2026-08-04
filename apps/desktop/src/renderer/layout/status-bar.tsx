import type { ReactElement } from 'react';

export function StatusBar(): ReactElement {
  return (
    <footer
      aria-label="Application status"
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '0 var(--space-4)',
        height: 'var(--status-bar-height)',
        background: 'var(--color-status-bar-bg)',
        borderTop: '1px solid var(--color-border)',
        fontSize: '0.6875rem',
        color: 'var(--color-text-muted)',
        flexShrink: 0,
        gap: 'var(--space-4)',
        overflow: 'hidden',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: 'var(--space-4)', overflow: 'hidden' }}>
        <span
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 'var(--space-1)',
            color: 'var(--color-success)',
            flexShrink: 0,
          }}
        >
          <span
            aria-hidden="true"
            style={{
              width: '6px',
              height: '6px',
              borderRadius: '50%',
              background: 'currentColor',
              display: 'inline-block',
            }}
          />
          Local only
        </span>
        <span style={{ color: 'var(--color-text-muted)', whiteSpace: 'nowrap' }}>
          Backend: Not configured
        </span>
      </div>
      <span style={{ whiteSpace: 'nowrap', flexShrink: 0 }}>
        Phase 3 · Step 14
      </span>
    </footer>
  );
}
