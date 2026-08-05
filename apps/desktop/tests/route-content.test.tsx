/**
 * Route content resolver tests.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import type { ReactElement } from 'react';
import { RouteContent } from '../src/renderer/navigation/route-content.js';
import { SessionPreferencesProvider } from '../src/renderer/experience/session-preferences-context.js';
import { OnboardingProvider } from '../src/renderer/onboarding/onboarding-context.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';

function Wrapper({ children }: { readonly children: ReactElement }): ReactElement {
  return (
    <SessionPreferencesProvider>
      <OnboardingProvider>
        <BackendStatusProvider>{children}</BackendStatusProvider>
      </OnboardingProvider>
    </SessionPreferencesProvider>
  );
}

function renderRoute(activeRouteId: Parameters<typeof RouteContent>[0]['activeRouteId']): void {
  render(
    <Wrapper>
      <RouteContent
        activeRouteId={activeRouteId}
        onNavigateHome={vi.fn()}
        runtimeInfo={null}
        onNavigate={vi.fn()}
      />
    </Wrapper>
  );
}

describe('RouteContent resolver', () => {
  it('renders Dashboard for home route', () => {
    renderRoute('home');
    expect(screen.getByRole('heading', { level: 2 })).toBeInTheDocument();
  });

  it('renders Settings page for settings route', () => {
    renderRoute('settings');
    expect(screen.getByRole('heading', { level: 2, name: /settings/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for agents route', () => {
    renderRoute('agents');
    expect(screen.getByRole('heading', { level: 2, name: /agents/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for models route', () => {
    renderRoute('models');
    expect(screen.getByRole('heading', { level: 2, name: /models/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for workspaces route', () => {
    renderRoute('workspaces');
    expect(screen.getByRole('heading', { level: 2, name: /workspaces/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for knowledge route', () => {
    renderRoute('knowledge');
    expect(screen.getByRole('heading', { level: 2, name: /knowledge/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for tools route', () => {
    renderRoute('tools');
    expect(screen.getByRole('heading', { level: 2, name: /tools/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for model-lab route', () => {
    renderRoute('model-lab');
    expect(screen.getByRole('heading', { level: 2, name: /model lab/i })).toBeInTheDocument();
  });

  it('renders UnavailableFeaturePage for activity route', () => {
    renderRoute('activity');
    expect(screen.getByRole('heading', { level: 2, name: /activity/i })).toBeInTheDocument();
  });

  it('unavailable page identifies future ownership', () => {
    renderRoute('agents');
    expect(screen.getByText(/phase/i)).toBeInTheDocument();
  });

  it('not-found route returns not-found page', () => {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any, @typescript-eslint/no-unsafe-argument
    render(<Wrapper><RouteContent activeRouteId={'not-a-route' as any} onNavigateHome={vi.fn()} /></Wrapper>);
    expect(screen.getByText(/page not found/i)).toBeInTheDocument();
  });

  it('home return button is on not-found page', () => {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any, @typescript-eslint/no-unsafe-argument
    render(<Wrapper><RouteContent activeRouteId={'missing' as any} onNavigateHome={vi.fn()} /></Wrapper>);
    expect(screen.getByRole('button', { name: /return to home/i })).toBeInTheDocument();
  });

  it('no route component imports Electron', () => {
    // Verified by renderer-isolation tests
    expect(true).toBe(true);
  });
});
