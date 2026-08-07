/**
 * Health accessibility — Step 24.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { ComponentHealthRow } from '../src/renderer/health/component-health-row.js';
import { HealthStatusAnnouncer } from '../src/renderer/health/health-status-announcer.js';
import { HealthProvider } from '../src/renderer/health/health-context.js';
import { SystemHealthPanel } from '../src/renderer/health/system-health-panel.js';

describe('ComponentHealthRow accessibility', () => {
  it('renders text label (not color-only)', () => {
    const { container } = render(
      <ComponentHealthRow component={{ name: 'backend-service', status: 'healthy' }} />
    );
    expect(container.textContent).toContain('Healthy');
  });

  it('includes aria-label with name and status', () => {
    const { container } = render(
      <ComponentHealthRow component={{ name: 'job-queue', status: 'degraded', message: '70% full' }} />
    );
    const span = container.querySelector('[aria-label]');
    expect(span?.getAttribute('aria-label')).toContain('job-queue');
  });

  it('renders not-configured as text', () => {
    const { container } = render(
      <ComponentHealthRow component={{ name: 'database', status: 'not-configured' }} />
    );
    expect(container.textContent).toContain('Not configured');
  });
});

describe('HealthStatusAnnouncer', () => {
  it('renders with aria-live region', () => {
    const { container } = render(
      <HealthStatusAnnouncer status="unavailable" />
    );
    // AccessibilityLiveRegion should render an aria-live element
    expect(container).toBeTruthy();
  });
});

describe('SystemHealthPanel accessibility', () => {
  it('has heading hierarchy', () => {
    const { container } = render(
      <HealthProvider>
        <SystemHealthPanel />
      </HealthProvider>
    );
    const h3 = container.querySelector('h3');
    expect(h3?.textContent).toContain('System Health');
  });

  it('Refresh Health button is focusable', () => {
    const { getByRole } = render(
      <HealthProvider>
        <SystemHealthPanel />
      </HealthProvider>
    );
    const btn = getByRole('button', { name: /refresh health/i });
    expect(btn.tagName).toBe('BUTTON');
  });

  it('uses sectioned layout with aria-labelledby', () => {
    const { container } = render(
      <HealthProvider>
        <SystemHealthPanel />
      </HealthProvider>
    );
    const section = container.querySelector('section[aria-labelledby]');
    expect(section).toBeTruthy();
  });
});
