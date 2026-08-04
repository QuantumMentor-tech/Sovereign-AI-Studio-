import { useEffect, useState } from 'react';
import { AppShell } from './layout/app-shell.js';
import type { AppRuntimeInfo } from '../shared/contracts/app-runtime-info.js';
import { SessionPreferencesProvider } from './experience/session-preferences-context.js';
import { OnboardingProvider } from './onboarding/onboarding-context.js';

/**
 * Root application component.
 * Owns the single runtime-info IPC call.
 * Wraps with session preference and onboarding providers.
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
          color: 'var(--sov-color-danger-text)',
          fontFamily: 'system-ui, sans-serif',
          padding: 'var(--sov-space-8)',
          textAlign: 'center',
          background: 'var(--sov-color-canvas)',
        }}
      >
        Failed to initialise runtime: {ipcError}
      </div>
    );
  }

  return (
    <SessionPreferencesProvider>
      <OnboardingProvider>
        <AppShell runtimeInfo={runtimeInfo} />
      </OnboardingProvider>
    </SessionPreferencesProvider>
  );
}
