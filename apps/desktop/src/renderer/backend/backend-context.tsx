/**
 * Renderer backend status context — Step 21 (hardened).
 * - Tracks current revision
 * - Ignores stale events (revision ≤ current)
 * - Ignores duplicate events
 * - Never polls, never stores token/host/port/PID
 * - Never imports Electron or Node modules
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
  revision: 0,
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

/** Validate that a status snapshot has a valid revision. */
function isValidSnapshot(snap: unknown): snap is BackendStatusSnapshot {
  if (typeof snap !== 'object' || snap === null) return false;
  const s = snap as Record<string, unknown>;
  return (
    typeof s['revision'] === 'number' &&
    Number.isInteger(s['revision']) &&
    s['revision'] >= 0 &&
    typeof s['status'] === 'string' &&
    typeof s['service'] === 'string'
  );
}

export function BackendStatusProvider({ children }: { children: ReactNode }): ReactElement {
  const [status, setStatus] = useState<BackendStatusSnapshot>(INITIAL_STATUS);
  const [isRestartPending, setIsRestartPending] = useState(false);
  const unsubscribeRef = useRef<(() => void) | null>(null);
  const currentRevisionRef = useRef<number>(0);

  const applyStatus = useCallback((snap: BackendStatusSnapshot) => {
    if (!isValidSnapshot(snap)) return;
    // Ignore stale or duplicate revisions
    if (snap.revision <= currentRevisionRef.current && snap.revision !== 0) return;
    currentRevisionRef.current = snap.revision;
    setStatus(snap);
  }, []);

  useEffect(() => {
    // Request initial status
    void window.sovereign?.backend?.getStatus().then((snap) => {
      if (snap) applyStatus(snap);
    }).catch(() => { /* preload unavailable in test environments */ });

    // Subscribe to status changes
    const unsub = window.sovereign?.backend?.onStatusChanged((snap) => {
      applyStatus(snap);
    });
    unsubscribeRef.current = unsub ?? null;

    return () => {
      unsubscribeRef.current?.();
      unsubscribeRef.current = null;
    };
  }, [applyStatus]);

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
