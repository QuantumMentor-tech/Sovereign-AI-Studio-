/**
 * Health context — Step 24.
 * Subscribes to IPC push events. Provides current health snapshot.
 */
import {
  createContext, useCallback, useContext, useEffect, useState,
  type ReactElement, type ReactNode,
} from 'react';
import type { HealthSnapshot } from '../../shared/health-contracts.js';
import { INITIAL_HEALTH_SNAPSHOT, isHealthSnapshot } from '../../shared/health-contracts.js';

interface HealthContextValue {
  readonly health: HealthSnapshot;
  readonly refresh: () => void;
}

const HealthContext = createContext<HealthContextValue | null>(null);

export function HealthProvider({ children }: { children: ReactNode }): ReactElement {
  const [health, setHealth] = useState<HealthSnapshot>(INITIAL_HEALTH_SNAPSHOT);

  useEffect(() => {
    // Get current snapshot on mount
    void window.sovereign?.health?.get().then((snap) => {
      if (isHealthSnapshot(snap)) setHealth(snap);
    });

    // Subscribe to changes
    const unsub = window.sovereign?.health?.onChanged((snap) => {
      if (isHealthSnapshot(snap)) setHealth(snap);
    });
    return () => { unsub?.(); };
  }, []);

  const refresh = useCallback(() => {
    void window.sovereign?.health?.refresh().then((snap) => {
      if (isHealthSnapshot(snap)) setHealth(snap);
    });
  }, []);

  return (
    <HealthContext.Provider value={{ health, refresh }}>
      {children}
    </HealthContext.Provider>
  );
}

export function useHealth(): HealthContextValue {
  const ctx = useContext(HealthContext);
  if (ctx === null) throw new Error('useHealth must be used within HealthProvider');
  return ctx;
}
