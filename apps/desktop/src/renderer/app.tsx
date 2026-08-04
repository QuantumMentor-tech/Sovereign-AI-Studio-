import { useEffect, useState } from 'react';
import { AppShell } from './layout/app-shell.js';
import type { AppRuntimeInfo } from '../shared/contracts/app-runtime-info.js';

/**
 * Root application component.
 * Owns the single runtime-info IPC call.
 * Passes data to AppShell — no duplicate IPC calls.
 */
export function App(): React.ReactElement {
  const [runtimeInfo, setRuntimeInfo] = useState<AppRuntimeInfo | null>(null);
  const [ipcError, setIpcError] = useState<string | null>(null);

  useEffect(() => {
    void (async () => {
      try {
        const info = await window.sovereign.desktop.getAppRuntimeInfo();
        setRuntimeInfo(info);
      } catch (err) {
        setIpcError(err instanceof Error ? err.message : 'IPC call failed');
      }
    })();
  }, []);

  if (ipcError !== null) {
    return (
      <div
        role="alert"
        data-theme="dark"
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          height: '100vh',
          color: 'var(--color-error)',
          fontFamily: 'system-ui, sans-serif',
          padding: 'var(--space-8)',
          textAlign: 'center',
          background: 'var(--color-bg)',
        }}
      >
        Failed to initialise runtime: {ipcError}
      </div>
    );
  }

  return <AppShell runtimeInfo={runtimeInfo} />;
}
