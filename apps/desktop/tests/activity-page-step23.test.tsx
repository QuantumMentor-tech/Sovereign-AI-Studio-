/**
 * Activity page — Step 23 rendering tests.
 * @vitest-environment jsdom
 */
import { describe, it, expect, vi } from 'vitest';
import { render } from '@testing-library/react';
import { ActivityPage } from '../src/renderer/activity/activity-page.js';

vi.mock('../src/renderer/backend/backend-context.js', () => ({
  useBackendStatus: () => ({
    status: { status: 'ready', revision: 1, service: 'sovereign-backend', canRetry: false, canRestart: false },
  }),
  BackendProvider: ({ children }: { children: React.ReactNode }) => <>{children}</>,
}));

describe('ActivityPage step 23', () => {
  it('renders without crashing', () => {
    const { container } = render(<ActivityPage />);
    expect(container).toBeTruthy();
  });

  it('shows Activity heading', () => {
    const { getByText } = render(<ActivityPage />);
    expect(getByText('Activity')).toBeInTheDocument();
  });

  it('renders the SSE info notice', () => {
    const { container } = render(<ActivityPage />);
    expect(container.textContent).toContain('SSE');
  });

  it('has accessible section structure', () => {
    const { container } = render(<ActivityPage />);
    const sections = container.querySelectorAll('section');
    expect(sections.length).toBeGreaterThan(0);
  });

  it('renders Recent Jobs section', () => {
    const { container } = render(<ActivityPage />);
    expect(container.textContent).toContain('Recent Jobs');
  });
});
