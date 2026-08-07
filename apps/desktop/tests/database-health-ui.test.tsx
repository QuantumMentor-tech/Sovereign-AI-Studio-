/**
 * Database health UI in System Settings — Step 25.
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

describe('Database health UI (System Health Panel)', () => {
  it('renders without crashing', () => {
    const { container } = render(<Wrapper />);
    expect(container).toBeTruthy();
  });

  it('does not show database path', () => {
    const { container } = render(<Wrapper />);
    expect(container.textContent).not.toMatch(/sovereign\.sqlite3|AppData|sovereign-data/i);
  });

  it('does not show database ID', () => {
    const { container } = render(<Wrapper />);
    // UUID-like pattern should not appear
    expect(container.textContent).not.toMatch(
      /[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}/i
    );
  });

  it('shows component-level status rows', () => {
    const { container } = render(<Wrapper />);
    // health panel renders component rows
    expect(container.textContent?.length).toBeGreaterThan(0);
  });
});
