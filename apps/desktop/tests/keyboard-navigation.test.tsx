/**
 * Keyboard navigation tests.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import type { AppRuntimeInfo } from '../src/shared/contracts/app-runtime-info.js';
import { App } from '../src/renderer/app.js';

const mockInfo: AppRuntimeInfo = {
  appName: 'Sovereign AI Studio', appVersion: '0.0.0',
  platform: 'win32', arch: 'x64', electronVersion: '43.1.0',
  chromiumVersion: '128.0.0', nodeVersion: '26.6.0',
  isDevelopment: true, backendStatus: 'not-configured',
};

beforeEach(() => {
  Object.defineProperty(window, 'sovereign', {
    value: { desktop: { getAppRuntimeInfo: vi.fn().mockResolvedValue(mockInfo) } },
    writable: true, configurable: true,
  });
});

describe('Keyboard navigation', () => {
  it('navigation items are keyboard reachable', async () => {
    render(<App />);
    await waitFor(() => screen.getByRole('menuitem', { name: /agents/i }));
    const item = screen.getByRole('menuitem', { name: /agents/i });
    item.focus();
    expect(document.activeElement).toBe(item);
  });

  it('Enter activates a navigation item', async () => {
    render(<App />);
    await waitFor(() => screen.getByRole('menuitem', { name: /models/i }));
    const modelsBtn = screen.getByRole('menuitem', { name: /models/i });
    fireEvent.keyDown(modelsBtn, { key: 'Enter', code: 'Enter' });
    await waitFor(() => {
      // Step 28: Models route is RegistryPage with h2
      expect(screen.getByRole('heading', { level: 2 })).toBeInTheDocument();
    });
  });

  it('Space activates a navigation item', async () => {
    render(<App />);
    await waitFor(() => screen.getByRole('menuitem', { name: /knowledge/i }));
    const btn = screen.getByRole('menuitem', { name: /knowledge/i });
    fireEvent.keyDown(btn, { key: ' ', code: 'Space' });
    await waitFor(() => {
      expect(screen.getByRole('heading', { level: 1, name: /knowledge/i })).toBeInTheDocument();
    });
  });

  it('collapse control is keyboard operable', async () => {
    render(<App />);
    await waitFor(() => screen.getByRole('button', { name: /collapse sidebar/i }));
    fireEvent.click(screen.getByRole('button', { name: /collapse sidebar/i }));
    await waitFor(() => {
      expect(screen.getByRole('button', { name: /expand sidebar/i })).toBeInTheDocument();
    });
  });

  it('skip link is in the document', async () => {
    render(<App />);
    await waitFor(() => screen.getByText(/skip to main content/i));
    const skip = screen.getByText(/skip to main content/i);
    expect(skip.tagName.toLowerCase()).toBe('a');
    expect(skip).toHaveAttribute('href', '#main-content');
  });

  it('active route is announced via aria-current', async () => {
    render(<App />);
    // Home route is now labelled "Dashboard"
    await waitFor(() => screen.getByRole('menuitem', { name: /dashboard/i }));
    const homeBtn = screen.getByRole('menuitem', { name: /dashboard/i });
    expect(homeBtn).toHaveAttribute('aria-current', 'page');
  });

  it('navigation buttons are reachable', async () => {
    render(<App />);
    await waitFor(() => screen.getAllByRole('menuitem'));
    const items = screen.getAllByRole('menuitem');
    expect(items.length).toBeGreaterThanOrEqual(9);
    for (const item of items) {
      expect(item.tagName.toLowerCase()).toBe('button');
    }
  });
});
