/**
 * Profile context — Step 26.
 * Loads profile when backend is ready. Tracks draft separately from saved.
 * No browser storage. Revision-conflict safe. Backend-unavailable safe.
 */
import {
  createContext, useCallback, useContext, useEffect, useState,
  type ReactElement, type ReactNode,
} from 'react';
import type { ProfileSnapshot, ProfileUpdateRequest } from '../../shared/profile-contracts.js';
import { isProfileSnapshot } from '../../shared/profile-contracts.js';
import { useBackendStatus } from '../backend/backend-context.js';

interface ProfileContextValue {
  readonly profile: ProfileSnapshot | null;
  readonly isLoading: boolean;
  readonly isSaving: boolean;
  readonly isDirty: boolean;
  readonly conflictError: string | null;
  readonly saveError: string | null;
  readonly loadProfile: () => void;
  readonly saveProfile: (req: ProfileUpdateRequest) => Promise<boolean>;
  readonly clearErrors: () => void;
}

const ProfileContext = createContext<ProfileContextValue | null>(null);

export function ProfileProvider({ children }: { children: ReactNode }): ReactElement {
  const [profile, setProfile] = useState<ProfileSnapshot | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [isDirty, setIsDirty] = useState(false);
  const [conflictError, setConflictError] = useState<string | null>(null);
  const [saveError, setSaveError] = useState<string | null>(null);
  const { status: backendStatus } = useBackendStatus();

  const isReady = backendStatus.status === 'ready' || backendStatus.status === 'degraded';

  const loadProfile = useCallback(() => {
    if (!isReady) return;
    setIsLoading(true);
    void window.sovereign?.profile?.get().then((snap) => {
      if (isProfileSnapshot(snap)) setProfile(snap);
    }).catch(() => {
      // Backend unavailable — keep existing values
    }).finally(() => setIsLoading(false));
  }, [isReady]);

  useEffect(() => {
    if (isReady) loadProfile();
    else setProfile(null);
  }, [backendStatus.status]);

  const saveProfile = useCallback(async (req: ProfileUpdateRequest): Promise<boolean> => {
    if (!isReady) { setSaveError('Backend is not available.'); return false; }
    setIsSaving(true);
    setSaveError(null);
    setConflictError(null);
    try {
      const result = await window.sovereign?.profile?.update(req);
      if (result === undefined) { setSaveError('Save failed.'); return false; }
      if (result.conflict) {
        setConflictError('Changes were made by another session. Reloading latest profile.');
        if (isProfileSnapshot(result.snapshot)) setProfile(result.snapshot);
        setIsDirty(false);
        return false;
      }
      if (isProfileSnapshot(result.snapshot)) { setProfile(result.snapshot); setIsDirty(false); }
      return true;
    } catch {
      setSaveError('Could not save profile. Backend may be unavailable.');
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
    <ProfileContext.Provider value={{
      profile, isLoading, isSaving, isDirty,
      conflictError, saveError,
      loadProfile, saveProfile, clearErrors,
    }}>
      {children}
    </ProfileContext.Provider>
  );
}

export function useProfile(): ProfileContextValue {
  const ctx = useContext(ProfileContext);
  if (ctx === null) throw new Error('useProfile must be used within ProfileProvider');
  return ctx;
}
