import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactElement,
  type ReactNode,
} from 'react';
import type {
  InterfaceDensity,
  MotionPreference,
  SessionPreferences,
  SessionPreferencesContextValue,
} from './session-preferences-types.js';
import { DEFAULT_SESSION_PREFERENCES } from './default-session-preferences.js';
import { applySessionPreferences } from './apply-session-preferences.js';

const SessionPreferencesContext = createContext<SessionPreferencesContextValue | null>(null);

interface SessionPreferencesProviderProps {
  readonly children: ReactNode;
}

export function SessionPreferencesProvider({
  children,
}: SessionPreferencesProviderProps): ReactElement {
  const [prefs, setPrefs] = useState<SessionPreferences>(DEFAULT_SESSION_PREFERENCES);

  // Apply to document root on every change
  useEffect(() => {
    applySessionPreferences(prefs.interfaceDensity, prefs.motionPreference);
  }, [prefs.interfaceDensity, prefs.motionPreference]);

  const setInterfaceDensity = useCallback((value: InterfaceDensity) => {
    setPrefs((prev) => ({ ...prev, interfaceDensity: value }));
  }, []);

  const setMotionPreference = useCallback((value: MotionPreference) => {
    setPrefs((prev) => ({ ...prev, motionPreference: value }));
  }, []);

  const setShowRuntimeDetails = useCallback((value: boolean) => {
    setPrefs((prev) => ({ ...prev, showRuntimeDetails: value }));
  }, []);

  const resetSessionPreferences = useCallback(() => {
    setPrefs(DEFAULT_SESSION_PREFERENCES);
  }, []);

  const value: SessionPreferencesContextValue = {
    ...prefs,
    setInterfaceDensity,
    setMotionPreference,
    setShowRuntimeDetails,
    resetSessionPreferences,
  };

  return (
    <SessionPreferencesContext.Provider value={value}>
      {children}
    </SessionPreferencesContext.Provider>
  );
}

export function useSessionPreferences(): SessionPreferencesContextValue {
  const ctx = useContext(SessionPreferencesContext);
  if (ctx === null) {
    throw new Error('useSessionPreferences must be used within SessionPreferencesProvider');
  }
  return ctx;
}
