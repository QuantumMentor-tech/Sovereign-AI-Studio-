/**
 * Workspace form — Step 27.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { WorkspaceForm } from '../src/renderer/workspaces/workspace-form.js';

describe('WorkspaceForm', () => {
  it('renders without crashing', () => {
    const { container } = render(<WorkspaceForm projectId="p1" />);
    expect(container).toBeTruthy();
  });

  it('has Workspace Name label', () => {
    const { getByLabelText } = render(<WorkspaceForm projectId="p1" />);
    expect(getByLabelText(/workspace name/i)).toBeInTheDocument();
  });

  it('has Workspace Type label', () => {
    const { getByLabelText } = render(<WorkspaceForm projectId="p1" />);
    expect(getByLabelText(/workspace type/i)).toBeInTheDocument();
  });

  it('has all workspace type options', () => {
    const { getByLabelText } = render(<WorkspaceForm projectId="p1" />);
    const sel = getByLabelText(/workspace type/i) as HTMLSelectElement;
    const options = Array.from(sel.options).map(o => o.value);
    expect(options).toContain('general');
    expect(options).toContain('development');
    expect(options).toContain('research');
    expect(options).toContain('documentation');
    expect(options).toContain('testing');
  });

  it('no directory or git field', () => {
    const { container } = render(<WorkspaceForm projectId="p1" />);
    expect(container.textContent).not.toMatch(/directory|git repository|clone/i);
  });

  it('explicitly states no directories are created', () => {
    const { container } = render(<WorkspaceForm projectId="p1" />);
    expect(container.textContent).toContain('directories');
  });
});
