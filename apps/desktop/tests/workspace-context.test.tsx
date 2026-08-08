/**
 * Workspace context — Step 27.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { WorkspaceProvider, useWorkspace } from '../src/renderer/workspaces/workspace-context.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function TestChild(): ReactElement {
  const { projects } = useWorkspace();
  return <span data-testid="count">{projects.length}</span>;
}

function Wrapper(): ReactElement {
  return (
    <BackendStatusProvider>
      <WorkspaceProvider>
        <TestChild />
      </WorkspaceProvider>
    </BackendStatusProvider>
  );
}

describe('WorkspaceProvider', () => {
  it('renders without crashing', () => {
    const { container } = render(<Wrapper />);
    expect(container).toBeTruthy();
  });

  it('throws when used outside provider', () => {
    function Fail(): ReactElement {
      let threw = false;
      try { useWorkspace(); } catch { threw = true; }
      return <span data-testid="threw">{String(threw)}</span>;
    }
    const { getByTestId } = render(<Fail />);
    expect(getByTestId('threw').textContent).toBe('true');
  });
});
