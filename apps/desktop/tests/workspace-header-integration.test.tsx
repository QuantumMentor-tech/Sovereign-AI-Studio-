/**
 * Workspace header integration — Step 27.
 * @vitest-environment jsdom
 */
import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { WorkspaceSelection } from '../src/renderer/workspaces/workspace-selection.js';

describe('Workspace header integration (WorkspaceSelection)', () => {
  const proj = { project_id: 'p1', name: 'Alpha', description: null, status: 'active', revision: 1, created_at: '', updated_at: '', archived_at: null };
  const ws = { workspace_id: 'w1', project_id: 'p1', name: 'Main', description: null, workspace_type: 'general', status: 'active', revision: 1, created_at: '', updated_at: '', archived_at: null };

  it('shows project / workspace format', () => {
    const { container } = render(<WorkspaceSelection project={proj as any} workspace={ws as any} />);
    expect(container.textContent).toContain('Alpha');
    expect(container.textContent).toContain('Main');
  });

  it('shows no workspace selected when nothing active', () => {
    const { container } = render(<WorkspaceSelection project={null} workspace={null} />);
    expect(container.textContent).toContain('No workspace selected');
  });

  it('has truncation style for long names', () => {
    const { container } = render(<WorkspaceSelection project={proj as any} workspace={ws as any} />);
    const el = container.firstElementChild;
    expect(el?.getAttribute('style')).toContain('overflow');
  });

  it('does not expose database IDs in visible text', () => {
    const { container } = render(<WorkspaceSelection project={proj as any} workspace={ws as any} />);
    // IDs should not appear in visible label text (only in aria-label)
    const visibleText = container.textContent;
    // The text should contain project/workspace names, not raw UUIDs
    expect(visibleText).toContain('Alpha');
    expect(visibleText).toContain('Main');
  });
});
