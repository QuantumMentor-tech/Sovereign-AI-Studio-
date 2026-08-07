/**
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import type { ReactElement } from 'react';
import { SettingsPage } from '../src/renderer/settings/settings-page.js';
import { SessionPreferencesProvider } from '../src/renderer/experience/session-preferences-context.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import { HealthProvider } from '../src/renderer/health/health-context.js';

function wrapper({ children }: { readonly children: ReactElement }): ReactElement {
  return (
    <SessionPreferencesProvider>
      <BackendStatusProvider>
        <HealthProvider>{children}</HealthProvider>
      </BackendStatusProvider>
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

describe('SettingsPage', () => {
  it('renders settings heading', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={mockRuntime} /> }));
    expect(screen.getByRole('heading', { level: 2, name: /settings/i })).toBeInTheDocument();
  });

  it('renders four tabs', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={mockRuntime} /> }));
    expect(screen.getAllByRole('tab')).toHaveLength(4);
  });

  it('general tab is active by default', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={mockRuntime} /> }));
    expect(screen.getByRole('tab', { name: 'General' })).toHaveAttribute('aria-selected', 'true');
  });

  it('shows session-only notice', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={mockRuntime} /> }));
    // Session notice text can appear in the visible panel
    const sessionTexts = screen.getAllByText(/session/i);
    expect(sessionTexts.length).toBeGreaterThan(0);
  });

  it('has no Save button', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={mockRuntime} /> }));
    expect(screen.queryByRole('button', { name: /save/i })).toBeNull();
  });

  it('has reset button', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={mockRuntime} /> }));
    expect(screen.getByRole('button', { name: /reset/i })).toBeInTheDocument();
  });

  it('privacy tab shows read-only status', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={mockRuntime} /> }));
    fireEvent.click(screen.getByRole('tab', { name: /privacy/i }));
    expect(screen.getAllByText(/disabled|enabled|not configured/i).length).toBeGreaterThan(0);
  });

  it('system tab shows runtime info', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={mockRuntime} /> }));
    fireEvent.click(screen.getByRole('tab', { name: 'System' }));
    expect(screen.getByText(/0\.0\.0/)).toBeInTheDocument();
  });

  it('has no API key field', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={mockRuntime} /> }));
    expect(screen.queryByLabelText(/api key/i)).toBeNull();
    expect(screen.queryByPlaceholderText(/api key/i)).toBeNull();
  });

  it('has no account form', () => {
    render(wrapper({ children: <SettingsPage runtimeInfo={mockRuntime} /> }));
    expect(screen.queryByLabelText(/email/i)).toBeNull();
    expect(screen.queryByLabelText(/password/i)).toBeNull();
  });
});
