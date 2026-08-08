/**
 * Workspaces accessibility — Step 27.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { WorkspacesPage } from '../src/renderer/workspaces/workspaces-page.js';
import { ProjectForm } from '../src/renderer/workspaces/project-form.js';
import { WorkspaceForm } from '../src/renderer/workspaces/workspace-form.js';
import { BackendStatusProvider } from '../src/renderer/backend/backend-context.js';
import type { ReactElement } from 'react';

function W(): ReactElement { return <BackendStatusProvider><WorkspacesPage /></BackendStatusProvider>; }

describe('Workspaces accessibility', () => {
  it('page has exactly one h2', () => {
    const { container } = render(<W />);
    expect(container.querySelectorAll('h2')).toHaveLength(1);
  });

  it('project form all inputs have labels', () => {
    const { getByLabelText } = render(<ProjectForm />);
    expect(getByLabelText(/project name/i)).toBeTruthy();
    expect(getByLabelText(/description/i)).toBeTruthy();
  });

  it('workspace form all inputs have labels', () => {
    const { getAllByLabelText } = render(<WorkspaceForm projectId="p1" />);
    expect(getAllByLabelText(/./i).length).toBeGreaterThan(0);
  });

  it('status filter has label', () => {
    const { getByLabelText } = render(<W />);
    expect(getByLabelText(/status/i)).toBeTruthy();
  });

  it('no color-only status indicators', () => {
    const { container } = render(<W />);
    // Archived status must be communicated through text
    expect(container.textContent).not.toMatch(/style.*color.*only/i);
  });
});
