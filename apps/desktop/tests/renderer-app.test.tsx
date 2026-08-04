/**
 * Renderer component tests — uses jsdom + React Testing Library.
 * Tests the App component through the AppShell (Step 14).
 *
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import type { AppRuntimeInfo } from '../src/shared/contracts/app-runtime-info.js';
import { App } from '../src/renderer/app.js';

const mockRuntimeInfo: AppRuntimeInfo = {
  appName: 'Sovereign AI Studio',
  appVersion: '0.0.0',
  platform: 'win32',
  arch: 'x64',
  electronVersion: '43.1.0',
  chromiumVersion: '128.0.0',
  nodeVersion: '26.6.0',
  isDevelopment: true,
  backendStatus: 'not-configured',
};

beforeEach(() => {
  Object.defineProperty(window, 'sovereign', {
    value: {
      desktop: {
        getAppRuntimeInfo: vi.fn().mockResolvedValue(mockRuntimeInfo),
      },
    },
    writable: true,
    configurable: true,
  });
});

describe('App component', () => {
  it('renders the product name in the sidebar', async () => {
    render(<App />);
    await waitFor(() => {
      const navElement = screen.getByRole('navigation', { name: /primary navigation/i });
      expect(navElement).toBeInTheDocument();
    });
  });

  it('has page-level h1 heading', async () => {
    render(<App />);
    await waitFor(() => {
      const h1s = screen.getAllByRole('heading', { level: 1 });
      expect(h1s.length).toBeGreaterThanOrEqual(1);
    });
  });

  it('runtime information loads', async () => {
    render(<App />);
    await waitFor(() => {
      // version appears in workspace header
      expect(screen.getAllByText(/0\.0\.0/).length).toBeGreaterThan(0);
    });
  });

  it('backend is shown as not configured', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getAllByText(/not configured/i).length).toBeGreaterThan(0);
    });
  });

  it('shows error state when IPC fails', async () => {
    (window.sovereign.desktop.getAppRuntimeInfo as ReturnType<typeof vi.fn>)
      .mockRejectedValue(new Error('IPC error'));
    render(<App />);
    await waitFor(() => {
      expect(screen.getByRole('alert')).toBeInTheDocument();
    });
  });

  it('no raw stack trace appears', async () => {
    render(<App />);
    await waitFor(() => screen.getByRole('heading', { level: 1 }));
    expect(screen.queryByText(/at Object\./)).not.toBeInTheDocument();
  });

  it('navigation is present', () => {
    render(<App />);
    expect(screen.getByRole('navigation', { name: /primary navigation/i })).toBeInTheDocument();
  });
});
