/**
 * Preferences context — Step 26.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { PreferencesProvider, usePreferences } from '../src/renderer/preferences/preferences-context.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function Wrapper({ children }: { children: ReactElement }): ReactElement {
  return (
    <BackendStatusProvider>
      <PreferencesProvider>{children}</PreferencesProvider>
    </BackendStatusProvider>
  );
}

function TestChild(): ReactElement {
  const { preferences } = usePreferences();
  return <span data-testid="motion">{preferences?.motion_preference ?? 'none'}</span>;
}

describe('PreferencesProvider', () => {
  it('renders without crashing', () => {
    const { container } = render(<Wrapper><TestChild /></Wrapper>);
    expect(container).toBeTruthy();
  });

  it('throws when used outside provider', () => {
    function FailingChild(): ReactElement {
      let threw = false;
      try { usePreferences(); } catch { threw = true; }
      return <span data-testid="threw">{String(threw)}</span>;
    }
    const { getByTestId } = render(<FailingChild />);
    expect(getByTestId('threw').textContent).toBe('true');
  });
});
