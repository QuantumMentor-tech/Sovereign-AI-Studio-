/**
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import type { ReactElement } from 'react';
import { DashboardPage } from '../src/renderer/dashboard/dashboard-page.js';
import { SessionPreferencesProvider } from '../src/renderer/experience/session-preferences-context.js';
import { OnboardingProvider } from '../src/renderer/onboarding/onboarding-context.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';

function wrapper({ children }: { readonly children: ReactElement }): ReactElement {
  return (
    <SessionPreferencesProvider>
      <OnboardingProvider>
        <BackendStatusProvider>{children}</BackendStatusProvider>
      </OnboardingProvider>
    </SessionPreferencesProvider>
  );
}

const mockRuntime = {
  appName: 'Sovereign AI Studio',
  appVersion: '0.0.0',
  platform: 'win32',
  arch: 'x64',
  electronVersion: '43.1.0',
  chromiumVersion: '128.0.0',
  nodeVersion: '26.6.0',
  isDevelopment: true,
  backendStatus: 'not-configured' as const,
};

function renderDashboard(showRuntime = true) {
  return render(
    wrapper({ children: <DashboardPage runtimeInfo={mockRuntime} onNavigate={vi.fn()} /> })
  );
}

describe('DashboardPage', () => {
  it('renders a page heading', () => {
    renderDashboard();
    expect(screen.getByRole('heading', { level: 2 })).toBeInTheDocument();
  });

  it('renders product identity', () => {
    renderDashboard();
    // Product name appears in welcome card
    const headings = screen.getAllByText(/Sovereign AI Studio/i);
    expect(headings.length).toBeGreaterThan(0);
  });

  it('shows backend status', () => {
    renderDashboard();
    // Backend status is shown (starting/not configured/etc.)
    const statusTexts = screen.getAllByText(/starting|not configured|ready|failed|unavailable/i);
    expect(statusTexts.length).toBeGreaterThan(0);
  });

  it('shows local-only status', () => {
    renderDashboard();
    expect(screen.getAllByText(/local/i).length).toBeGreaterThan(0);
  });

  it('shows guided setup button', () => {
    renderDashboard();
    expect(screen.getByRole('button', { name: /guided setup|start/i })).toBeInTheDocument();
  });

  it('opens onboarding when start button is clicked', () => {
    renderDashboard();
    fireEvent.click(screen.getByRole('button', { name: /guided setup|start/i }));
    // Onboarding dialog should now be open
    expect(document.querySelector('dialog')).not.toBeNull();
  });

  it('renders quick navigation items', () => {
    renderDashboard();
    // Multiple navigation buttons should exist
    const buttons = screen.getAllByRole('button');
    expect(buttons.length).toBeGreaterThan(1);
  });

  it('contains no fake charts', () => {
    renderDashboard();
    expect(document.querySelector('canvas')).toBeNull();
    expect(document.querySelector('svg[data-chart]')).toBeNull();
  });

  it('contains no fake metrics', () => {
    renderDashboard();
    expect(screen.queryByText(/agents running/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/tokens used/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/cost/i)).not.toBeInTheDocument();
  });
});
