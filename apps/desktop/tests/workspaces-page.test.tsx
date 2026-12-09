/**
 * Workspaces page — Step 27.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { WorkspacesPage } from '../src/renderer/workspaces/workspaces-page.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function Wrapper(): ReactElement {
  return <BackendStatusProvider><WorkspacesPage /></BackendStatusProvider>;
}

describe('WorkspacesPage', () => {
  it('renders without crashing', () => {
    const { container } = render(<Wrapper />);
    expect(container).toBeTruthy();
  });

  it('has one h2 heading', () => {
    const { container } = render(<Wrapper />);
    const h2 = container.querySelectorAll('h2');
    expect(h2).toHaveLength(1);
    expect(h2[0]!.textContent).toContain('Workspaces');
  });

  it('has search input', () => {
    const { getByLabelText } = render(<Wrapper />);
    expect(getByLabelText(/search projects/i)).toBeInTheDocument();
  });

  it('has New Project button', () => {
    const { getByRole } = render(<Wrapper />);
    expect(getByRole('button', { name: /new project/i })).toBeInTheDocument();
  });

  it('has section landmark', () => {
    const { container } = render(<Wrapper />);
    expect(container.querySelector('section[aria-labelledby]')).toBeTruthy();
  });
});
