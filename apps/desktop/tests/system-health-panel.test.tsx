/**
 * System Health Panel — Step 24.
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

describe('SystemHealthPanel', () => {
  it('renders without crashing', () => {
    const { container } = render(<Wrapper />);
    expect(container).toBeTruthy();
  });

  it('shows System Health heading', () => {
    const { getByText } = render(<Wrapper />);
    expect(getByText('System Health')).toBeInTheDocument();
  });

  it('shows Refresh Health button', () => {
    const { getByRole } = render(<Wrapper />);
    const btn = getByRole('button', { name: /refresh health/i });
    expect(btn).toBeInTheDocument();
  });

  it('has accessible section landmark', () => {
    const { container } = render(<Wrapper />);
    const section = container.querySelector('section');
    expect(section).toBeTruthy();
  });

  it('does not contain log paths', () => {
    const { container } = render(<Wrapper />);
    expect(container.textContent).not.toMatch(/AppData|\.log|\.jsonl|\/var\/log/);
  });

  it('does not contain Open Logs or Export Logs', () => {
    const { container } = render(<Wrapper />);
    expect(container.textContent).not.toMatch(/open logs|export logs|delete logs/i);
  });
});
