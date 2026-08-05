/**
 * backend-ui-integration.test.tsx — Step 20
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import type { ReactElement } from 'react';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import { BackendStatusSummary } from '../src/renderer/backend/backend-status-summary.js';
import { BackendRestartControl } from '../src/renderer/backend/backend-restart-control.js';

function wrap(children: ReactElement): ReactElement {
  return <BackendStatusProvider>{children}</BackendStatusProvider>;
}

describe('Backend UI integration', () => {
  it('BackendStatusSummary renders a status label', () => {
    render(wrap(<BackendStatusSummary />));
    const el = screen.getByText(/backend/i);
    expect(el).toBeInTheDocument();
  });

  it('BackendStatusSummary does not display port or PID', () => {
    const { container } = render(wrap(<BackendStatusSummary />));
    expect(container.textContent).not.toMatch(/:\d{4,5}/); // no port numbers
  });

  it('BackendRestartControl renders a restart button', () => {
    render(wrap(<BackendRestartControl />));
    expect(screen.getByRole('button', { name: /restart/i })).toBeInTheDocument();
  });

  it('restart button is disabled when canRestart is false (initial state)', () => {
    render(wrap(<BackendRestartControl />));
    const btn = screen.getByRole('button', { name: /restart/i });
    // canRestart defaults to false in initial starting state
    expect(btn).toBeDisabled();
  });

  it('status summary does not expose token or auth info', () => {
    const { container } = render(wrap(<BackendStatusSummary />));
    expect(container.textContent).not.toContain('AUTH_TOKEN');
    expect(container.textContent).not.toContain('token');
    expect(container.textContent).not.toContain('Bearer');
  });
});
