/**
 * Database schema health UI tests — Step 29.
 * Verifies schema governance state doesn't leak sensitive info in UI.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { HealthProvider } from '../src/renderer/health/health-context.js';
import { SystemHealthPanel } from '../src/renderer/health/system-health-panel.js';

function Wrapper() {
  return (
    <HealthProvider>
      <SystemHealthPanel />
    </HealthProvider>
  );
}

describe('Database schema health UI (Step 29)', () => {
  it('renders health panel without crashing', () => {
    const { container } = render(<Wrapper />);
    expect(container).toBeTruthy();
  });

  it('does not expose database file path in UI', () => {
    const { container } = render(<Wrapper />);
    expect(container.textContent).not.toMatch(/sovereign\.sqlite3/i);
    expect(container.textContent).not.toMatch(/AppData/i);
    expect(container.textContent).not.toMatch(/sovereign-data/i);
  });

  it('does not expose full schema fingerprint (64-char hash)', () => {
    const { container } = render(<Wrapper />);
    // Full fingerprint is 64 hex chars — should never appear
    expect(container.textContent).not.toMatch(/[0-9a-f]{64}/i);
  });

  it('does not expose database ID UUID', () => {
    const { container } = render(<Wrapper />);
    expect(container.textContent).not.toMatch(
      /[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}/i,
    );
  });

  it('does not expose raw SQL', () => {
    const { container } = render(<Wrapper />);
    const text = container.textContent ?? '';
    expect(text.toLowerCase()).not.toContain('create table');
    expect(text.toLowerCase()).not.toContain('select *');
    expect(text.toLowerCase()).not.toContain('begin immediate');
  });

  it('health panel content is non-empty', () => {
    const { container } = render(<Wrapper />);
    expect((container.textContent ?? '').length).toBeGreaterThan(0);
  });
});
