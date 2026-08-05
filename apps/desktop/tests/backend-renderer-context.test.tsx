/**
 * backend-renderer-context.test.tsx — Step 20
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BackendStatusProvider, useBackendStatus } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function StatusDisplay(): ReactElement {
  const { status } = useBackendStatus();
  return <div data-testid="status">{status.status}</div>;
}

describe('BackendStatusProvider', () => {
  it('provides initial starting status', () => {
    render(
      <BackendStatusProvider>
        <StatusDisplay />
      </BackendStatusProvider>
    );
    expect(screen.getByTestId('status').textContent).toBe('starting');
  });

  it('throws when useBackendStatus is used outside provider', () => {
    const originalError = console.error;
    console.error = () => {};
    try {
      expect(() => render(<StatusDisplay />)).toThrow('BackendStatusProvider');
    } finally {
      console.error = originalError;
    }
  });

  it('status does not contain token field', () => {
    render(
      <BackendStatusProvider>
        <StatusDisplay />
      </BackendStatusProvider>
    );
    const statusEl = screen.getByTestId('status');
    expect(statusEl.textContent).not.toContain('token');
    expect(statusEl.textContent).not.toContain('AUTH_TOKEN');
  });
});
