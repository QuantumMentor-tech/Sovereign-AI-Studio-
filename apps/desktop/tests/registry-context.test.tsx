/**
 * Registry context — Step 28.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { RegistryProvider, useRegistry } from '../src/renderer/registry/registry-context.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function TestChild(): ReactElement {
  const { items, activeKind } = useRegistry();
  return <span data-testid="kind">{activeKind}-{items.length}</span>;
}

function Wrapper(): ReactElement {
  return <BackendStatusProvider><RegistryProvider><TestChild /></RegistryProvider></BackendStatusProvider>;
}

describe('RegistryProvider', () => {
  it('renders without crashing', () => {
    const { container } = render(<Wrapper />);
    expect(container).toBeTruthy();
  });

  it('starts with model kind', () => {
    const { getByTestId } = render(<Wrapper />);
    expect(getByTestId('kind').textContent).toContain('model');
  });

  it('throws when used outside provider', () => {
    function Fail(): ReactElement {
      let threw = false;
      try { useRegistry(); } catch { threw = true; }
      return <span data-testid="threw">{String(threw)}</span>;
    }
    const { getByTestId } = render(<Fail />);
    expect(getByTestId('threw').textContent).toBe('true');
  });
});
