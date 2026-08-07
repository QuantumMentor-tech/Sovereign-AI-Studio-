/**
 * Health context — Step 24.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { HealthProvider, useHealth } from '../src/renderer/health/health-context.js';
import type { ReactElement } from 'react';

function TestChild(): ReactElement {
  const { health } = useHealth();
  return <span data-testid="status">{health.overall_status}</span>;
}

describe('HealthProvider', () => {
  it('renders without crashing', () => {
    const { container } = render(
      <HealthProvider>
        <TestChild />
      </HealthProvider>
    );
    expect(container).toBeTruthy();
  });

  it('provides initial unavailable status', () => {
    const { getByTestId } = render(
      <HealthProvider>
        <TestChild />
      </HealthProvider>
    );
    expect(getByTestId('status').textContent).toBe('unavailable');
  });

  it('throws when used outside provider', () => {
    function FailingChild(): ReactElement {
      let thrown = false;
      try { useHealth(); } catch { thrown = true; }
      return <span data-testid="threw">{String(thrown)}</span>;
    }
    const { getByTestId } = render(<FailingChild />);
    expect(getByTestId('threw').textContent).toBe('true');
  });
});
