/**
 * Renderer component tests — uses jsdom + React Testing Library.
 * Mocks window.sovereign bridge. Does not launch Electron.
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
  // Mock the typed window.sovereign bridge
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
  it('renders the product name', async () => {
    render(<App />);
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('Sovereign AI Studio');
  });

  it('has exactly one h1 heading', () => {
    render(<App />);
    const h1s = screen.getAllByRole('heading', { level: 1 });
    expect(h1s).toHaveLength(1);
  });

  it('shows loading state initially', () => {
    render(<App />);
    expect(screen.getByText(/loading runtime information/i)).toBeInTheDocument();
  });

  it('renders runtime information after IPC resolves', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getByText('0.0.0')).toBeInTheDocument();
    });
  });

  it('displays backend as not configured', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getByText('not-configured')).toBeInTheDocument();
    });
  });

  it('displays foundation status cards', async () => {
    render(<App />);
    await waitFor(() => {
      expect(screen.getByText('Desktop shell')).toBeInTheDocument();
      expect(screen.getByText('Python backend')).toBeInTheDocument();
    });
  });

  it('shows safe error state when IPC fails', async () => {
    (window.sovereign.desktop.getAppRuntimeInfo as ReturnType<typeof vi.fn>)
      .mockRejectedValue(new Error('IPC error'));

    render(<App />);
    await waitFor(() => {
      expect(screen.getByRole('alert')).toBeInTheDocument();
    });
  });

  it('does not contain fake action buttons', () => {
    render(<App />);
    const buttons = screen.queryAllByRole('button');
    // Foundation screen has no action buttons
    expect(buttons).toHaveLength(0);
  });

  it('loading state is accessible (aria-live)', () => {
    render(<App />);
    const liveRegion = screen.getByText(/loading runtime information/i).closest('[aria-live]');
    expect(liveRegion).not.toBeNull();
  });
});
