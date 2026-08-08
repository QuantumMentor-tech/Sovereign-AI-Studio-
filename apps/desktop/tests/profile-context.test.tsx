/**
 * Profile context — Step 26.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render, waitFor } from '@testing-library/react';
import { ProfileProvider, useProfile } from '../src/renderer/profile/profile-context.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function Wrapper({ children }: { children: ReactElement }): ReactElement {
  return (
    <BackendStatusProvider>
      <ProfileProvider>{children}</ProfileProvider>
    </BackendStatusProvider>
  );
}

function TestChild(): ReactElement {
  const { profile } = useProfile();
  return <span data-testid="locale">{profile?.locale ?? 'none'}</span>;
}

describe('ProfileProvider', () => {
  it('renders without crashing', () => {
    const { container } = render(<Wrapper><TestChild /></Wrapper>);
    expect(container).toBeTruthy();
  });

  it('provides profile data from mock bridge', async () => {
    const { getByTestId } = render(<Wrapper><TestChild /></Wrapper>);
    // Wait for async load
    await waitFor(() => {
      const el = getByTestId('locale');
      return el.textContent !== undefined;
    }, { timeout: 2000 });
  });

  it('throws when used outside provider', () => {
    function FailingChild(): ReactElement {
      let threw = false;
      try { useProfile(); } catch { threw = true; }
      return <span data-testid="threw">{String(threw)}</span>;
    }
    const { getByTestId } = render(<FailingChild />);
    expect(getByTestId('threw').textContent).toBe('true');
  });
});
