/**
 * activity-page.test.tsx — Step 22
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import { ActivityPage } from '../src/renderer/activity/activity-page.js';
import type { ReactElement } from 'react';

function wrap(el: ReactElement): ReactElement {
  return <BackendStatusProvider>{el}</BackendStatusProvider>;
}

describe('ActivityPage', () => {
  it('renders page heading', () => {
    render(wrap(<ActivityPage />));
    expect(screen.getByRole('heading', { level: 2, name: /activity/i })).toBeInTheDocument();
  });

  it('shows backend not ready message when backend is starting', () => {
    render(wrap(<ActivityPage />));
    // Backend starts in 'starting' state in tests — shows the unavailable message
    expect(screen.getByText(/backend is not ready/i)).toBeInTheDocument();
  });

  it('no cancel action exists', () => {
    render(wrap(<ActivityPage />));
    const cancelButtons = screen.queryAllByRole('button', { name: /cancel/i });
    expect(cancelButtons).toHaveLength(0);
  });

  it('no progress percentage', () => {
    render(wrap(<ActivityPage />));
    expect(screen.queryByText(/%/)).toBeNull();
  });
});
