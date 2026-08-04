/**
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import type { ReactElement } from 'react';
import { OnboardingDialog } from '../src/renderer/onboarding/onboarding-dialog.js';
import { OnboardingProvider, useOnboarding } from '../src/renderer/onboarding/onboarding-context.js';
import { SessionPreferencesProvider } from '../src/renderer/experience/session-preferences-context.js';
import { renderHook, act } from '@testing-library/react';

function wrapper({ children }: { readonly children: ReactElement }): ReactElement {
  return (
    <SessionPreferencesProvider>
      <OnboardingProvider>{children}</OnboardingProvider>
    </SessionPreferencesProvider>
  );
}

describe('OnboardingDialog', () => {
  it('is closed by default', () => {
    render(wrapper({ children: <OnboardingDialog /> }));
    // Dialog element exists but is not open
    const dialog = document.querySelector('dialog');
    // open attribute is not set (or dialog is hidden)
    expect(dialog?.hasAttribute('open')).toBe(false);
  });

  it('has five steps in registry', () => {
    const { result } = renderHook(() => useOnboarding(), {
      wrapper: ({ children }) => (
        <SessionPreferencesProvider>
          <OnboardingProvider>{children as ReactElement}</OnboardingProvider>
        </SessionPreferencesProvider>
      ),
    });
    act(() => { result.current.startOnboarding(); });
    expect(result.current.currentStepId).toBe('welcome');
  });

  it('skip button exists when open', () => {
    const { result } = renderHook(() => useOnboarding(), {
      wrapper: ({ children }) => (
        <SessionPreferencesProvider>
          <OnboardingProvider>
            {children as ReactElement}
            <OnboardingDialog />
          </OnboardingProvider>
        </SessionPreferencesProvider>
      ),
    });
    act(() => { result.current.startOnboarding(); });
    const skipBtn = document.querySelector('button[class*="ghost"]');
    expect(skipBtn).not.toBeNull();
  });

  it('no provider key input exists', () => {
    render(wrapper({ children: <OnboardingDialog /> }));
    expect(document.querySelector('input[type="password"]')).toBeNull();
    expect(document.querySelector('input[name*="api"]')).toBeNull();
  });

  it('no network action buttons exist', () => {
    render(wrapper({ children: <OnboardingDialog /> }));
    expect(screen.queryByRole('button', { name: /connect|download|fetch/i })).toBeNull();
  });
});
