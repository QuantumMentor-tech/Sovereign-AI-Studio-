/**
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { renderHook, act } from '@testing-library/react';
import type { ReactElement, ReactNode } from 'react';
import { OnboardingProvider, useOnboarding } from '../src/renderer/onboarding/onboarding-context.js';
import { ONBOARDING_STEPS } from '../src/renderer/onboarding/onboarding-steps.js';

function wrapper({ children }: { children: ReactNode }): ReactElement {
  return <OnboardingProvider>{children as ReactElement}</OnboardingProvider>;
}

describe('Onboarding state', () => {
  it('defaults to not-started', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    expect(result.current.status).toBe('not-started');
  });

  it('defaults to closed', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    expect(result.current.isOpen).toBe(false);
  });

  it('has exactly five steps', () => {
    expect(ONBOARDING_STEPS).toHaveLength(5);
  });

  it('step IDs are welcome, privacy, interface, navigation, finish', () => {
    const ids = ONBOARDING_STEPS.map((s) => s.id);
    expect(ids).toEqual(['welcome', 'privacy', 'interface', 'navigation', 'finish']);
  });

  it('start action sets in-progress and opens', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    act(() => { result.current.startOnboarding(); });
    expect(result.current.status).toBe('in-progress');
    expect(result.current.isOpen).toBe(true);
  });

  it('close action closes dialog but preserves status', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    act(() => { result.current.startOnboarding(); });
    act(() => { result.current.closeOnboarding(); });
    expect(result.current.isOpen).toBe(false);
    expect(result.current.status).toBe('in-progress');
  });

  it('next step advances currentStepId', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    act(() => { result.current.startOnboarding(); });
    expect(result.current.currentStepId).toBe('welcome');
    act(() => { result.current.nextStep(); });
    expect(result.current.currentStepId).toBe('privacy');
  });

  it('previous step goes back', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    act(() => { result.current.startOnboarding(); });
    act(() => { result.current.nextStep(); });
    act(() => { result.current.previousStep(); });
    expect(result.current.currentStepId).toBe('welcome');
  });

  it('skip sets skipped status and closes', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    act(() => { result.current.startOnboarding(); });
    act(() => { result.current.skipOnboarding(); });
    expect(result.current.status).toBe('skipped');
    expect(result.current.isOpen).toBe(false);
  });

  it('complete sets completed status and closes', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    act(() => { result.current.startOnboarding(); });
    act(() => { result.current.completeOnboarding(); });
    expect(result.current.status).toBe('completed');
    expect(result.current.isOpen).toBe(false);
  });

  it('restart resets to welcome and opens', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    act(() => { result.current.startOnboarding(); });
    act(() => { result.current.nextStep(); });
    act(() => { result.current.restartOnboarding(); });
    expect(result.current.currentStepId).toBe('welcome');
    expect(result.current.isOpen).toBe(true);
  });

  it('goToStep accepts valid step ID', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    act(() => { result.current.startOnboarding(); });
    act(() => { result.current.goToStep('navigation'); });
    expect(result.current.currentStepId).toBe('navigation');
  });

  it('goToStep ignores invalid step ID', () => {
    const { result } = renderHook(() => useOnboarding(), { wrapper });
    act(() => { result.current.startOnboarding(); });
    const before = result.current.currentStepId;
    act(() => { result.current.goToStep('not-a-step' as never); });
    expect(result.current.currentStepId).toBe(before);
  });
});
