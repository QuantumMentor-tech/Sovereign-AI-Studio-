/**
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import type { ReactElement, ReactNode } from 'react';
import { SessionPreferencesProvider, useSessionPreferences } from '../src/renderer/experience/session-preferences-context.js';
import { DEFAULT_SESSION_PREFERENCES } from '../src/renderer/experience/default-session-preferences.js';

function wrapper({ children }: { children: ReactNode }): ReactElement {
  return <SessionPreferencesProvider>{children as ReactElement}</SessionPreferencesProvider>;
}

describe('Session preferences', () => {
  it('defaults to comfortable density', () => {
    const { result } = renderHook(() => useSessionPreferences(), { wrapper });
    expect(result.current.interfaceDensity).toBe('comfortable');
  });

  it('defaults to system motion', () => {
    const { result } = renderHook(() => useSessionPreferences(), { wrapper });
    expect(result.current.motionPreference).toBe('system');
  });

  it('defaults to runtime details visible', () => {
    const { result } = renderHook(() => useSessionPreferences(), { wrapper });
    expect(result.current.showRuntimeDetails).toBe(true);
  });

  it('sets density to compact', () => {
    const { result } = renderHook(() => useSessionPreferences(), { wrapper });
    act(() => { result.current.setInterfaceDensity('compact'); });
    expect(result.current.interfaceDensity).toBe('compact');
  });

  it('sets motion to reduced', () => {
    const { result } = renderHook(() => useSessionPreferences(), { wrapper });
    act(() => { result.current.setMotionPreference('reduced'); });
    expect(result.current.motionPreference).toBe('reduced');
  });

  it('hides runtime details', () => {
    const { result } = renderHook(() => useSessionPreferences(), { wrapper });
    act(() => { result.current.setShowRuntimeDetails(false); });
    expect(result.current.showRuntimeDetails).toBe(false);
  });

  it('reset restores defaults', () => {
    const { result } = renderHook(() => useSessionPreferences(), { wrapper });
    act(() => { result.current.setInterfaceDensity('compact'); });
    act(() => { result.current.resetSessionPreferences(); });
    expect(result.current.interfaceDensity).toBe(DEFAULT_SESSION_PREFERENCES.interfaceDensity);
    expect(result.current.motionPreference).toBe(DEFAULT_SESSION_PREFERENCES.motionPreference);
    expect(result.current.showRuntimeDetails).toBe(DEFAULT_SESSION_PREFERENCES.showRuntimeDetails);
  });

  it('does not expose a generic setter', () => {
    const { result } = renderHook(() => useSessionPreferences(), { wrapper });
    expect((result.current as unknown as Record<string, unknown>)['setPrefs']).toBeUndefined();
    expect((result.current as unknown as Record<string, unknown>)['setState']).toBeUndefined();
  });
});
