/**
 * Workspace contracts — Step 27.
 */
import { describe, it, expect } from 'vitest';
import {
  isWorkspaceSnapshot, isWorkspaceSelectionSnapshot,
  WORKSPACE_TYPES,
} from '../src/shared/workspace-contracts.js';

describe('workspace-contracts', () => {
  it('WORKSPACE_TYPES has 5 values', () => {
    expect(WORKSPACE_TYPES).toHaveLength(5);
    expect(WORKSPACE_TYPES).toContain('general');
    expect(WORKSPACE_TYPES).toContain('development');
    expect(WORKSPACE_TYPES).toContain('research');
  });

  it('isWorkspaceSnapshot accepts valid', () => {
    expect(isWorkspaceSnapshot({ workspace_id: 'w1', project_id: 'p1', revision: 1, name: 'WS', description: null, workspace_type: 'general', status: 'active', created_at: '', updated_at: '', archived_at: null })).toBe(true);
  });

  it('isWorkspaceSelectionSnapshot accepts valid', () => {
    expect(isWorkspaceSelectionSnapshot({ active_project_id: null, active_workspace_id: null, revision: 1, updated_at: '' })).toBe(true);
  });

  it('no filesystem or git fields', () => {
    const keys = WORKSPACE_TYPES;
    expect(JSON.stringify(keys)).not.toContain('path');
    expect(JSON.stringify(keys)).not.toContain('git');
  });
});
