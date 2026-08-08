/**
 * Preferences settings form — Step 26.
 * Accessible. Labels on all fields. No theme selector. No secrets.
 */
import { useState, useEffect, useCallback, type ReactElement } from 'react';
import { Stack, Button, Alert } from '@sovereign/design-system';
import { usePreferences } from './preferences-context.js';
import type { PreferencesPatchRequest, MotionPreference } from '../../shared/preferences-contracts.js';

const MOTION_OPTIONS: { value: MotionPreference; label: string }[] = [
  { value: 'system', label: 'System default' },
  { value: 'reduced', label: 'Reduced motion' },
  { value: 'full', label: 'Full motion' },
];

export function PreferencesForm(): ReactElement {
  const { preferences, isLoading, isSaving, conflictError, saveError, savePreferences, clearErrors } = usePreferences();

  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [restoreLastRoute, setRestoreLastRoute] = useState(true);
  const [motionPreference, setMotionPreference] = useState<MotionPreference>('system');
  const [savedMessage, setSavedMessage] = useState<string | null>(null);

  useEffect(() => {
    if (preferences !== null) {
      setSidebarCollapsed(preferences.sidebar_collapsed);
      setRestoreLastRoute(preferences.restore_last_route);
      setMotionPreference(preferences.motion_preference);
    }
  }, [preferences]);

  const handleSave = useCallback(async () => {
    clearErrors();
    setSavedMessage(null);
    if (!preferences) return;

    const req: PreferencesPatchRequest = {
      sidebar_collapsed: sidebarCollapsed,
      restore_last_route: restoreLastRoute,
      motion_preference: motionPreference,
      expected_revision: preferences.revision,
    };

    const ok = await savePreferences(req);
    if (ok) setSavedMessage('Preferences saved.');
  }, [preferences, sidebarCollapsed, restoreLastRoute, motionPreference, savePreferences, clearErrors]);

  const handleReset = useCallback(() => {
    if (preferences !== null) {
      setSidebarCollapsed(preferences.sidebar_collapsed);
      setRestoreLastRoute(preferences.restore_last_route);
      setMotionPreference(preferences.motion_preference);
    }
    clearErrors();
    setSavedMessage(null);
  }, [preferences, clearErrors]);

  const isBackendUnavailable = !preferences && !isLoading;

  return (
    <section aria-labelledby="preferences-form-heading">
      <h4
        id="preferences-form-heading"
        style={{ margin: '0 0 var(--sov-space-3)', fontSize: 'var(--sov-font-size-300)', fontWeight: 'var(--sov-font-weight-semibold)', color: 'var(--sov-color-text-primary)' }}
      >
        Preferences
      </h4>

      {isBackendUnavailable && (
        <Alert intent="warning">Preferences not available — backend is not ready.</Alert>
      )}
      {conflictError && <Alert intent="warning" aria-live="polite">{conflictError}</Alert>}
      {saveError && <Alert intent="warning" aria-live="polite">{saveError}</Alert>}
      {savedMessage && <Alert intent="success" aria-live="polite">{savedMessage}</Alert>}

      <Stack gap={3} style={{ marginTop: 'var(--sov-space-3)' }}>
        {/* Onboarding — read-only */}
        {preferences !== null && (
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 'var(--sov-font-size-200)' }}>
            <span style={{ color: 'var(--sov-color-text-tertiary)' }}>Onboarding completed</span>
            <span style={{ color: 'var(--sov-color-text-primary)' }}>
              {preferences.onboarding_completed ? 'Yes' : 'No'}
            </span>
          </div>
        )}

        {/* Sidebar default */}
        <div>
          <label
            htmlFor="sidebar-collapsed"
            style={{ display: 'flex', alignItems: 'center', gap: 'var(--sov-space-2)', cursor: 'pointer', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}
          >
            <input
              id="sidebar-collapsed"
              type="checkbox"
              checked={sidebarCollapsed}
              onChange={(e) => setSidebarCollapsed(e.target.checked)}
              disabled={isBackendUnavailable || isSaving}
            />
            Sidebar collapsed by default
          </label>
        </div>

        {/* Restore last route */}
        <div>
          <label
            htmlFor="restore-last-route"
            style={{ display: 'flex', alignItems: 'center', gap: 'var(--sov-space-2)', cursor: 'pointer', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}
          >
            <input
              id="restore-last-route"
              type="checkbox"
              checked={restoreLastRoute}
              onChange={(e) => setRestoreLastRoute(e.target.checked)}
              disabled={isBackendUnavailable || isSaving}
            />
            Restore last page on startup
          </label>
        </div>

        {/* Motion preference */}
        <div>
          <label
            htmlFor="motion-preference"
            style={{ display: 'block', marginBottom: 'var(--sov-space-1)', fontSize: 'var(--sov-font-size-200)', color: 'var(--sov-color-text-secondary)' }}
          >
            Motion preference
          </label>
          <select
            id="motion-preference"
            value={motionPreference}
            onChange={(e) => setMotionPreference(e.target.value as MotionPreference)}
            disabled={isBackendUnavailable || isSaving}
            style={{
              padding: 'var(--sov-space-2) var(--sov-space-3)',
              background: 'var(--sov-color-surface-raised)',
              border: '1px solid var(--sov-color-border-default)',
              borderRadius: 'var(--sov-radius-sm)',
              color: 'var(--sov-color-text-primary)',
              fontSize: 'var(--sov-font-size-200)',
            }}
          >
            {MOTION_OPTIONS.map(opt => (
              <option key={opt.value} value={opt.value}>{opt.label}</option>
            ))}
          </select>
          <p style={{ margin: 'var(--sov-space-1) 0 0', fontSize: 'var(--sov-font-size-100)', color: 'var(--sov-color-text-tertiary)' }}>
            Affects animations. Accessibility focus indicators are never disabled.
          </p>
        </div>

        <div style={{ display: 'flex', gap: 'var(--sov-space-3)' }}>
          <Button
            variant="primary"
            size="sm"
            onClick={() => { void handleSave(); }}
            disabled={isBackendUnavailable || isSaving || isLoading}
            aria-busy={isSaving ? 'true' : undefined}
          >
            {isSaving ? 'Saving…' : 'Save Preferences'}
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
      </Stack>
    </section>
  );
}
