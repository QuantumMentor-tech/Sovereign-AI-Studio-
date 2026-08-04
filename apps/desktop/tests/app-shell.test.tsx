/**
 * App shell integration tests.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import type { AppRuntimeInfo } from '../src/shared/contracts/app-runtime-info.js';
import { App } from '../src/renderer/app.js';

const mockInfo: AppRuntimeInfo = {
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
    value: { desktop: { getAppRuntimeInfo: vi.fn().mockResolvedValue(mockInfo) } },
    writable: true,
    configurable: true,
  });
});

describe('AppShell', () => {
  it('navigation region exists', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getByRole('navigation', { name: /primary navigation/i })).toBeInTheDocument();
    });
  });

  it('status bar exists', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getByRole('contentinfo')).toBeInTheDocument();
    });
  });

  it('main content region exists', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getByRole('main')).toBeInTheDocument();
    });
  });

  it('skip link exists', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getByText(/skip to main content/i)).toBeInTheDocument();
    });
  });

  it('home page heading renders by default', async () => {
    render(<App />);
    await waitFor(() => {
      // Dashboard is now the default interface
      expect(screen.getByRole('heading', { level: 2 })).toBeInTheDocument();
    });
  });

  it('navigating updates the page heading', async () => {
    render(<App />);
    await waitFor(() => screen.getByRole('menuitem', { name: /agents/i }));
    fireEvent.click(screen.getByRole('menuitem', { name: /agents/i }));
    await waitFor(() => {
      expect(screen.getByRole('heading', { level: 1, name: /agents/i })).toBeInTheDocument();
    });
  });

  it('placeholder page renders honestly', async () => {
    render(<App />);
    await waitFor(() => screen.getByRole('menuitem', { name: /models/i }));
    fireEvent.click(screen.getByRole('menuitem', { name: /models/i }));
    await waitFor(() => {
      // UnavailableFeaturePage now uses EmptyState with a heading
      expect(screen.getByRole('heading', { level: 2, name: /models/i })).toBeInTheDocument();
    });
  });

  it('backend not configured is shown', async () => {
    render(<App />);
    await waitFor(() => {
      // StatusBadge or workspace header shows not configured
      expect(screen.getAllByText(/not configured/i).length).toBeGreaterThan(0);
    });
  });

  it('no fake data is rendered', async () => {
    render(<App />);
    await waitFor(() => screen.getByRole('heading', { level: 1 }));
    // No fake counts or agent/model status should appear
    expect(screen.queryByText(/active agents:/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/running model:/i)).not.toBeInTheDocument();
  });
});
