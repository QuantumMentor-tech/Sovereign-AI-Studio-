/**
 * Registry context — Step 28.
 * Loads registry records. Never stores or exposes file paths.
 */
import {
  createContext, useCallback, useContext, useEffect, useState,
  type ReactElement, type ReactNode,
} from 'react';
import type { RegistryEntityKind, RegistryListQuery } from '../../shared/registry-contracts.js';
import { useBackendStatus } from '../backend/backend-context.js';

interface RegistryItem {
  readonly [key: string]: unknown;
}

interface RegistryContextValue {
  readonly items: readonly RegistryItem[];
  readonly activeKind: RegistryEntityKind;
  readonly isLoading: boolean;
  readonly error: string | null;
  readonly setKind: (kind: RegistryEntityKind) => void;
  readonly reload: (query?: RegistryListQuery) => void;
}

const RegistryContext = createContext<RegistryContextValue | null>(null);

export function RegistryProvider({ children }: { children: ReactNode }): ReactElement {
  const [items, setItems] = useState<readonly RegistryItem[]>([]);
  const [activeKind, setActiveKind] = useState<RegistryEntityKind>('model');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { status: backendStatus } = useBackendStatus();

  const isReady = backendStatus.status === 'ready' || backendStatus.status === 'degraded';

  const reload = useCallback((query?: RegistryListQuery) => {
    if (!isReady || !query?.project_id) { setItems([]); return; }
    setIsLoading(true);
    setError(null);
    void window.sovereign?.registry?.list(activeKind, query).then((result: unknown) => {
      const r = result as { items?: unknown[] } | null;
      setItems((r?.items ?? []) as RegistryItem[]);
    }).catch(() => {
      setError('Could not load registry. Backend may be unavailable.');
    }).finally(() => setIsLoading(false));
  }, [isReady, activeKind]);

  const setKind = useCallback((kind: RegistryEntityKind) => {
    setActiveKind(kind);
    setItems([]);
  }, []);

  useEffect(() => {
    if (!isReady) { setItems([]); }
  }, [backendStatus.status]);

  return (
    <RegistryContext.Provider value={{ items, activeKind, isLoading, error, setKind, reload }}>
      {children}
    </RegistryContext.Provider>
  );
}

export function useRegistry(): RegistryContextValue {
  const ctx = useContext(RegistryContext);
  if (ctx === null) throw new Error('useRegistry must be used within RegistryProvider');
  return ctx;
}
