/**
 * Workspace selection — Step 27.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { WorkspaceSelection } from '../src/renderer/workspaces/workspace-selection.js';

const mockProject = { project_id: 'p1', name: 'My Project', description: null, status: 'active', revision: 1, created_at: '', updated_at: '', archived_at: null };
const mockWorkspace = { workspace_id: 'w1', project_id: 'p1', name: 'Main WS', description: null, workspace_type: 'general', status: 'active', revision: 1, created_at: '', updated_at: '', archived_at: null };

describe('WorkspaceSelection', () => {
  it('shows project/workspace when both selected', () => {
    const { container } = render(<WorkspaceSelection project={mockProject as any} workspace={mockWorkspace as any} />);
    expect(container.textContent).toContain('My Project');
    expect(container.textContent).toContain('Main WS');
  });

  it('shows no workspace selected when null', () => {
    const { container } = render(<WorkspaceSelection project={null} workspace={null} />);
    expect(container.textContent).toContain('No workspace selected');
  });

  it('has accessible aria-label', () => {
    const { container } = render(<WorkspaceSelection project={mockProject as any} workspace={mockWorkspace as any} />);
    const el = container.querySelector('[aria-label]');
    expect(el).toBeTruthy();
  });
});
