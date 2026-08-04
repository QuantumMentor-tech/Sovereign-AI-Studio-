import { useEffect, useState } from 'react';
import { FoundationCard } from './components/foundation-card.js';
import type { AppRuntimeInfo } from '../shared/contracts/app-runtime-info.js';

type LoadState =
  | { kind: 'loading' }
  | { kind: 'ready'; info: AppRuntimeInfo }
  | { kind: 'error'; message: string };

/**
 * Foundation screen — honestly represents current project state.
 * Does not simulate or claim unimplemented functionality.
 */
export function App(): React.ReactElement {
  const [state, setState] = useState<LoadState>({ kind: 'loading' });

  useEffect(() => {
    void (async () => {
      try {
        const info = await window.sovereign.desktop.getAppRuntimeInfo();
        setState({ kind: 'ready', info });
      } catch (err) {
        const message = err instanceof Error ? err.message : 'IPC call failed';
        setState({ kind: 'error', message });
      }
    })();
  }, []);

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        minHeight: '100vh',
        background: 'var(--color-bg)',
      }}
    >
      {/* Header */}
      <header
        style={{
          padding: 'var(--space-6) var(--space-8)',
          borderBottom: '1px solid var(--color-border)',
          display: 'flex',
          alignItems: 'center',
          gap: 'var(--space-4)',
        }}
      >
        <div>
          <h1
            style={{
              fontSize: '1.25rem',
              fontWeight: 700,
              color: 'var(--color-text-primary)',
              margin: 0,
            }}
          >
            Sovereign AI Studio
          </h1>
          <p
            style={{
              fontSize: '0.8125rem',
              color: 'var(--color-text-muted)',
              marginTop: '2px',
            }}
          >
            Local-first AI workspace
          </p>
        </div>
        <span
          style={{
            marginLeft: 'auto',
            fontSize: '0.75rem',
            color: 'var(--color-accent)',
            background: 'var(--color-accent)18',
            padding: '3px 10px',
            borderRadius: '999px',
            border: '1px solid var(--color-accent)40',
            fontWeight: 600,
          }}
        >
          Foundation · Phase 3 Step 13
        </span>
      </header>

      {/* Main content */}
      <main
        style={{
          flex: 1,
          padding: 'var(--space-8)',
          display: 'flex',
          flexDirection: 'column',
          gap: 'var(--space-6)',
          maxWidth: '860px',
          width: '100%',
          margin: '0 auto',
        }}
      >
        {/* Platform status section */}
        <section aria-labelledby="platform-heading">
          <h2
            id="platform-heading"
            style={{
              fontSize: '0.875rem',
              fontWeight: 600,
              color: 'var(--color-text-muted)',
              textTransform: 'uppercase',
              letterSpacing: '0.06em',
              marginBottom: 'var(--space-4)',
            }}
          >
            Platform Status
          </h2>
          <div
            style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))',
              gap: 'var(--space-4)',
            }}
          >
            <FoundationCard label="Desktop shell" status="ready" detail="Secure renderer enabled" />
            <FoundationCard label="Preload bridge" status="ready" detail="Typed IPC channel active" />
            <FoundationCard label="Python backend" status="unavailable" detail="Not configured — Phase 4" />
            <FoundationCard label="Local models" status="unavailable" detail="Not configured — Phase 5" />
            <FoundationCard label="Specialist agents" status="unavailable" detail="Not configured — Phase 6" />
            <FoundationCard label="Tool runtime" status="unavailable" detail="Not configured — Phase 7" />
          </div>
        </section>

        {/* Runtime information section */}
        <section aria-labelledby="runtime-heading">
          <h2
            id="runtime-heading"
            style={{
              fontSize: '0.875rem',
              fontWeight: 600,
              color: 'var(--color-text-muted)',
              textTransform: 'uppercase',
              letterSpacing: '0.06em',
              marginBottom: 'var(--space-4)',
            }}
          >
            Runtime Information
          </h2>

          {state.kind === 'loading' && (
            <p
              aria-live="polite"
              aria-busy="true"
              style={{ color: 'var(--color-text-muted)', fontSize: '0.875rem' }}
            >
              Loading runtime information…
            </p>
          )}

          {state.kind === 'error' && (
            <div
              role="alert"
              style={{
                background: 'var(--color-surface)',
                border: '1px solid var(--color-error)',
                borderRadius: 'var(--radius-md)',
                padding: 'var(--space-4)',
                color: 'var(--color-error)',
                fontSize: '0.875rem',
              }}
            >
              Failed to load runtime information: {state.message}
            </div>
          )}

          {state.kind === 'ready' && (
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))',
                gap: 'var(--space-3)',
              }}
            >
              <RuntimeRow label="Version" value={state.info.appVersion} />
              <RuntimeRow label="Platform" value={`${state.info.platform} (${state.info.arch})`} />
              <RuntimeRow label="Electron" value={state.info.electronVersion} />
              <RuntimeRow label="Chromium" value={state.info.chromiumVersion} />
              <RuntimeRow label="Node (embedded)" value={state.info.nodeVersion} />
              <RuntimeRow label="Mode" value={state.info.isDevelopment ? 'Development' : 'Production'} />
              <RuntimeRow label="Backend" value={state.info.backendStatus} />
            </div>
          )}
        </section>
      </main>

      {/* Footer */}
      <footer
        style={{
          padding: 'var(--space-4) var(--space-8)',
          borderTop: '1px solid var(--color-border)',
          fontSize: '0.75rem',
          color: 'var(--color-text-muted)',
          display: 'flex',
          justifyContent: 'space-between',
        }}
      >
        <span>Sovereign AI Studio — Local-first. Specialist Agents. Human Control.</span>
        <span>Phase 3 Step 13 — Foundation</span>
      </footer>
    </div>
  );
}

function RuntimeRow({ label, value }: { label: string; value: string }): React.ReactElement {
  return (
    <div
      style={{
        background: 'var(--color-surface)',
        border: '1px solid var(--color-border)',
        borderRadius: 'var(--radius-sm)',
        padding: 'var(--space-3) var(--space-4)',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: 'var(--space-3)',
      }}
    >
      <span style={{ fontSize: '0.8125rem', color: 'var(--color-text-secondary)' }}>{label}</span>
      <span style={{ fontSize: '0.8125rem', color: 'var(--color-text-primary)', fontFamily: 'monospace' }}>
        {value}
      </span>
    </div>
  );
}
