/**
 * Renderer backend status context — Step 20.
 * Requests initial status from main, subscribes to status changes.
 * Never polls. Never stores token, host, port, or PID.
 * Never imports Electron or Node modules.
 */
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
  type ReactElement,
  type ReactNode,
} from 'react';
import type {
  BackendStatusSnapshot,
  BackendRestartResult,
} from '../../shared/backend-contracts.js';

interface BackendContextValue {
  readonly status: BackendStatusSnapshot;
  readonly isRestartPending: boolean;
  readonly restart: () => Promise<BackendRestartResult | null>;
}

const BackendContext = createContext<BackendContextValue | null>(null);

/** Initial status shown before first main-process update. */
const INITIAL_STATUS: BackendStatusSnapshot = {
  status: 'starting',
  service: 'sovereign-backend',
  backendVersion: null,
  apiProtocolVersion: null,
  capabilities: null,
  lastError: null,
  canRetry: false,
  canRestart: false,
  updatedAt: new Date().toISOString(),
};

export function BackendStatusProvider({ children }: { children: ReactNode }): ReactElement {
  const [status, setStatus] = useState<BackendStatusSnapshot>(INITIAL_STATUS);
  const [isRestartPending, setIsRestartPending] = useState(false);
  const unsubscribeRef = useRef<(() => void) | null>(null);

  useEffect(() => {
    // Request initial status
    void window.sovereign?.backend?.getStatus().then((snap) => {
      if (snap) setStatus(snap);
    }).catch(() => { /* preload unavailable in test environments */ });

    // Subscribe to status changes
    const unsub = window.sovereign?.backend?.onStatusChanged((snap) => {
      setStatus(snap);
    });
    unsubscribeRef.current = unsub ?? null;

    return () => {
      unsubscribeRef.current?.();
      unsubscribeRef.current = null;
    };
  }, []);

  const restart = useCallback(async (): Promise<BackendRestartResult | null> => {
    if (isRestartPending) return null;
    setIsRestartPending(true);
    try {
      const result = await window.sovereign?.backend?.restart();
      return result ?? null;
    } catch {
      return null;
    } finally {
      setIsRestartPending(false);
    }
  }, [isRestartPending]);

  return (
    <BackendContext.Provider value={{ status, isRestartPending, restart }}>
      {children}
    </BackendContext.Provider>
  );
}

export function useBackendStatus(): BackendContextValue {
  const ctx = useContext(BackendContext);
  if (ctx === null) {
    throw new Error('useBackendStatus must be used within BackendStatusProvider');
  }
  return ctx;
}
