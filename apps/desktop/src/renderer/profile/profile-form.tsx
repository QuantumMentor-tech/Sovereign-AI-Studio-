/**
 * Profile settings form — Step 26.
 * Accessible. Labels associated with fields. Errors announced. No secrets.
 */
import { useState, useEffect, useCallback, type ReactElement } from 'react';
import { Stack, Button, Alert } from '@sovereign/design-system';
import { useProfile } from './profile-context.js';
import type { ProfileUpdateRequest } from '../../shared/profile-contracts.js';

export function ProfileForm(): ReactElement {
  const { profile, isLoading, isSaving, conflictError, saveError, saveProfile, clearErrors } = useProfile();

  const [displayName, setDisplayName] = useState('');
  const [preferredName, setPreferredName] = useState('');
  const [locale, setLocale] = useState('en');
  const [timeZone, setTimeZone] = useState('UTC');
  const [validationError, setValidationError] = useState<string | null>(null);
  const [savedMessage, setSavedMessage] = useState<string | null>(null);

  // Sync form from loaded profile
  useEffect(() => {
    if (profile !== null) {
      setDisplayName(profile.display_name ?? '');
      setPreferredName(profile.preferred_name ?? '');
      setLocale(profile.locale);
      setTimeZone(profile.time_zone);
    }
  }, [profile]);

  const handleSave = useCallback(async () => {
    clearErrors();
    setValidationError(null);
    setSavedMessage(null);

    if (!profile) return;

    if (displayName.length > 80) {
      setValidationError('Display name must be at most 80 characters.');
      return;
    }
    if (preferredName.length > 50) {
      setValidationError('Preferred name must be at most 50 characters.');
      return;
    }

    const req: ProfileUpdateRequest = {
      display_name: displayName.trim() || null,
      preferred_name: preferredName.trim() || null,
      locale: locale.trim() || 'en',
      time_zone: timeZone.trim() || 'UTC',
      expected_revision: profile.revision,
    };

    const ok = await saveProfile(req);
    if (ok) setSavedMessage('Profile saved.');
  }, [profile, displayName, preferredName, locale, timeZone, saveProfile, clearErrors]);

  const handleReset = useCallback(() => {
    if (profile !== null) {
      setDisplayName(profile.display_name ?? '');
      setPreferredName(profile.preferred_name ?? '');
      setLocale(profile.locale);
      setTimeZone(profile.time_zone);
    }
    clearErrors();
    setValidationError(null);
    setSavedMessage(null);
  }, [profile, clearErrors]);

  const isBackendUnavailable = !profile && !isLoading;

  return (
    <section aria-labelledby="profile-form-heading">
      <h4
        id="profile-form-heading"
        style={{ margin: '0 0 var(--sov-space-3)', fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}
      >
        Profile
      </h4>

      {isBackendUnavailable && (
        <Alert intent="warning">Profile not available — backend is not ready.</Alert>
      )}
      {conflictError && <Alert intent="warning" aria-live="polite">{conflictError}</Alert>}
      {saveError && <Alert intent="warning" aria-live="polite">{saveError}</Alert>}
      {validationError && <Alert intent="warning" aria-live="polite">{validationError}</Alert>}
      {savedMessage && <Alert intent="success" aria-live="polite">{savedMessage}</Alert>}

      <Stack gap={3} style={{ marginTop: 'var(--sov-space-3)' }}>
        <div>
          <label
            htmlFor="display-name"
            style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}
          >
            Display Name
          </label>
          <input
            id="display-name"
            type="text"
            value={displayName}
            onChange={(e) => setDisplayName(e.target.value)}
            maxLength={80}
            disabled={isBackendUnavailable || isSaving}
            aria-describedby={validationError ? 'profile-form-error' : undefined}
            style={{
              width: '100%',
              padding: 'var(--sov-space-2) var(--sov-space-3)',
              background: 'var(--sov-color-surface-raised)',
              border: '1px solid var(--sov-color-border-default)',
              borderRadius: 'var(--sov-radius-sm)',
              color: 'var(--sov-color-text-primary)',
              fontSize: 'var(--sov-font-size-300)',
              boxSizing: 'border-box',
            }}
          />
        </div>

        <div>
          <label
            htmlFor="preferred-name"
            style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}
          >
            Preferred Name
          </label>
          <input
            id="preferred-name"
            type="text"
            value={preferredName}
            onChange={(e) => setPreferredName(e.target.value)}
            maxLength={50}
            disabled={isBackendUnavailable || isSaving}
            style={{
              width: '100%',
              padding: 'var(--sov-space-2) var(--sov-space-3)',
              background: 'var(--sov-color-surface-raised)',
              border: '1px solid var(--sov-color-border-default)',
              borderRadius: 'var(--sov-radius-sm)',
              color: 'var(--sov-color-text-primary)',
              fontSize: 'var(--sov-font-size-300)',
              boxSizing: 'border-box',
            }}
          />
        </div>

        <div>
          <label
            htmlFor="locale"
            style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}
          >
            Language (Locale)
          </label>
          <input
            id="locale"
            type="text"
            value={locale}
            onChange={(e) => setLocale(e.target.value)}
            maxLength={35}
            disabled={isBackendUnavailable || isSaving}
            aria-label="Language locale code (e.g. en, en-US)"
            style={{
              width: '100%',
              padding: 'var(--sov-space-2) var(--sov-space-3)',
              background: 'var(--sov-color-surface-raised)',
              border: '1px solid var(--sov-color-border-default)',
              borderRadius: 'var(--sov-radius-sm)',
              color: 'var(--sov-color-text-primary)',
              fontSize: 'var(--sov-font-size-300)',
              boxSizing: 'border-box',
            }}
          />
        </div>

        <div>
          <label
            htmlFor="time-zone"
            style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}
          >
            Time Zone
          </label>
          <input
            id="time-zone"
            type="text"
            value={timeZone}
            onChange={(e) => setTimeZone(e.target.value)}
            maxLength={100}
            disabled={isBackendUnavailable || isSaving}
            aria-label="IANA time zone identifier (e.g. UTC, Asia/Karachi)"
            style={{
              width: '100%',
              padding: 'var(--sov-space-2) var(--sov-space-3)',
              background: 'var(--sov-color-surface-raised)',
              border: '1px solid var(--sov-color-border-default)',
              borderRadius: 'var(--sov-radius-sm)',
              color: 'var(--sov-color-text-primary)',
              fontSize: 'var(--sov-font-size-300)',
              boxSizing: 'border-box',
            }}
          />
        </div>

        <div style={{ display: 'flex', gap: 'var(--sov-space-3)' }}>
          <Button
            variant="primary"
            size="sm"
            onClick={() => { void handleSave(); }}
            disabled={isBackendUnavailable || isSaving || isLoading}
            aria-busy={isSaving ? 'true' : undefined}
          >
            {isSaving ? 'Saving…' : 'Save Profile'}
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={handleReset}
            disabled={isSaving}
          >
            Reset
          </Button>
        </div>

        {profile && (
          <p style={{ margin: 0, fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
            Profile is stored locally. No data is sent to external servers.
          </p>
        )}
      </Stack>
    </section>
  );
}
