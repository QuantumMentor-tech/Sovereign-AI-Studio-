/**
 * Preferences context — Step 26.
 * Loads preferences when backend becomes ready. Saves through preload.
 * No browser storage. Revision-conflict safe.
 */
import {
  createContext, useCallback, useContext, useEffect, useState,
  type ReactElement, type ReactNode,
} from 'react';
import type { PreferencesSnapshot, PreferencesPatchRequest } from '../../shared/preferences-contracts.js';
import { isPreferencesSnapshot, DEFAULT_PREFERENCES } from '../../shared/preferences-contracts.js';
import { useBackendStatus } from '../backend/backend-context.js';

interface PreferencesContextValue {
  readonly preferences: PreferencesSnapshot | null;
  readonly isLoading: boolean;
  readonly isSaving: boolean;
  readonly conflictError: string | null;
  readonly saveError: string | null;
  readonly loadPreferences: () => void;
  readonly savePreferences: (req: PreferencesPatchRequest) => Promise<boolean>;
  readonly clearErrors: () => void;
}

const PreferencesContext = createContext<PreferencesContextValue | null>(null);

export function PreferencesProvider({ children }: { children: ReactNode }): ReactElement {
  const [preferences, setPreferences] = useState<PreferencesSnapshot | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [conflictError, setConflictError] = useState<string | null>(null);
  const [saveError, setSaveError] = useState<string | null>(null);
  const { status: backendStatus } = useBackendStatus();

  const isReady = backendStatus.status === 'ready' || backendStatus.status === 'degraded';

  const loadPreferences = useCallback(() => {
    if (!isReady) return;
    setIsLoading(true);
    void window.sovereign?.preferences?.get().then((snap) => {
      if (isPreferencesSnapshot(snap)) setPreferences(snap);
    }).catch(() => {
      // Backend unavailable — keep existing values
    }).finally(() => setIsLoading(false));
  }, [isReady]);

  useEffect(() => {
    if (isReady) loadPreferences();
    else setPreferences(null);
  }, [backendStatus.status]);

  const savePreferences = useCallback(async (req: PreferencesPatchRequest): Promise<boolean> => {
    if (!isReady) { setSaveError('Backend is not available.'); return false; }
    setIsSaving(true);
    setSaveError(null);
    setConflictError(null);
    try {
      const result = await window.sovereign?.preferences?.update(req);
      if (result === undefined) { setSaveError('Save failed.'); return false; }
      if (result.conflict) {
        setConflictError('Preferences were changed elsewhere. Reloading latest preferences.');
        if (isPreferencesSnapshot(result.snapshot)) setPreferences(result.snapshot);
        return false;
      }
      if (isPreferencesSnapshot(result.snapshot)) setPreferences(result.snapshot);
      return true;
    } catch {
      setSaveError('Could not save preferences. Backend may be unavailable.');
      return false;
    } finally {
      setIsSaving(false);
    }
  }, [isReady]);

  const clearErrors = useCallback(() => {
    setConflictError(null);
    setSaveError(null);
  }, []);

  return (
    <PreferencesContext.Provider value={{
      preferences, isLoading, isSaving,
      conflictError, saveError,
      loadPreferences, savePreferences, clearErrors,
    }}>
      {children}
    </PreferencesContext.Provider>
  );
}

export function usePreferences(): PreferencesContextValue {
  const ctx = useContext(PreferencesContext);
  if (ctx === null) throw new Error('usePreferences must be used within PreferencesProvider');
  return ctx;
}
