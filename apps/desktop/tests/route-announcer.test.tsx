/**
 * route-announcer.test.tsx
 * Tests for the RouteAnnouncer component — Step 18.
 * @vitest-environment jsdom
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, act, waitFor } from '@testing-library/react';
import { RouteAnnouncer } from '../src/renderer/accessibility/route-announcer.js';

describe('RouteAnnouncer', () => {
  it('renders a visually-hidden live region', () => {
    const { container } = render(
      <RouteAnnouncer activeRouteId="home" appIsReady={false} />
    );
    const region = container.querySelector('[role="status"]');
    expect(region).toBeTruthy();
    expect(region?.getAttribute('aria-live')).toBe('polite');
    expect(region?.getAttribute('aria-atomic')).toBe('true');
  });

  it('does not announce on initial render', () => {
    const { container } = render(
      <RouteAnnouncer activeRouteId="home" appIsReady={false} />
    );
    const region = container.querySelector('[role="status"]');
    expect(region?.textContent).toBe('');
  });

  it('does not announce before appIsReady', () => {
    const { container, rerender } = render(
      <RouteAnnouncer activeRouteId="home" appIsReady={false} />
    );
    rerender(<RouteAnnouncer activeRouteId="settings" appIsReady={false} />);
    const region = container.querySelector('[role="status"]');
    expect(region?.textContent ?? '').toBe('');
  });

  it('announces dashboard route with label not ID', async () => {
    const { container, rerender } = render(
      <RouteAnnouncer activeRouteId="home" appIsReady={true} />
    );
    // First render sets prevRoute to home without announcing
    await act(async () => {
      rerender(<RouteAnnouncer activeRouteId="settings" appIsReady={true} />);
    });
    const region = container.querySelector('[role="status"]');
    // Should say "Settings page" not "settings"
    await waitFor(() => {
      expect(region?.textContent).toContain('page');
    });
    expect(region?.textContent).not.toBe('settings');
    expect(region?.textContent?.toLowerCase()).not.toContain('home');
  });

  it('announces settings route change', async () => {
    const { container, rerender } = render(
      <RouteAnnouncer activeRouteId="home" appIsReady={true} />
    );
    await act(async () => {
      rerender(<RouteAnnouncer activeRouteId="settings" appIsReady={true} />);
    });
    const region = container.querySelector('[role="status"]');
    await waitFor(() => {
      expect(region?.textContent ?? '').toContain('Settings');
    });
  });

  it('announces placeholder route', async () => {
    const { container, rerender } = render(
      <RouteAnnouncer activeRouteId="home" appIsReady={true} />
    );
    await act(async () => {
      rerender(<RouteAnnouncer activeRouteId="models" appIsReady={true} />);
    });
    const region = container.querySelector('[role="status"]');
    await waitFor(() => {
      expect(region?.textContent ?? '').toContain('page');
    });
    // Must not expose raw route ID "models" — should say "Models page"
    expect(region?.textContent ?? '').not.toBe('models');
  });

  it('does not announce on identical route rerender', async () => {
    const { container, rerender } = render(
      <RouteAnnouncer activeRouteId="home" appIsReady={true} />
    );
    await act(async () => {
      rerender(<RouteAnnouncer activeRouteId="settings" appIsReady={true} />);
    });
    const firstText = container.querySelector('[role="status"]')?.textContent ?? '';
    await act(async () => {
      // Same route again — should not re-announce
      rerender(<RouteAnnouncer activeRouteId="settings" appIsReady={true} />);
    });
    const secondText = container.querySelector('[role="status"]')?.textContent ?? '';
    expect(firstText).toBe(secondText);
  });

  it('does not move visual focus on route change', async () => {
    const { container, rerender } = render(
      <RouteAnnouncer activeRouteId="home" appIsReady={true} />
    );
    const region = container.querySelector('[role="status"]');
    // The live region should NOT have tabIndex >= 0
    expect(region?.getAttribute('tabindex')).toBeNull();
    await act(async () => {
      rerender(<RouteAnnouncer activeRouteId="settings" appIsReady={true} />);
    });
    expect(document.activeElement).not.toBe(region);
  });

  it('uses data-sov-live attribute on the region', () => {
    const { container } = render(
      <RouteAnnouncer activeRouteId="home" appIsReady={false} />
    );
    const region = container.querySelector('[data-sov-live="route-announcer"]');
    expect(region).toBeTruthy();
  });
});
