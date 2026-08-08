/**
 * Project and workspace IPC validation — Step 27.
 */
import { describe, it, expect } from 'vitest';
import {
  validateProjectCreate,
  validateProjectUpdate,
  validateWorkspaceCreate,
  validateSelectionRequest,
} from '../src/main/workspaces/project-workspace-validation.js';

describe('validateProjectCreate', () => {
  it('accepts valid request', () => {
    const r = validateProjectCreate({ name: 'My Project', description: 'desc' });
    expect(r.name).toBe('My Project');
  });
  it('rejects empty name', () => {
    expect(() => validateProjectCreate({ name: '' })).toThrow();
  });
  it('trims name', () => {
    const r = validateProjectCreate({ name: '  Trimmed  ' });
    expect(r.name).toBe('Trimmed');
  });
  it('rejects name over 120 chars', () => {
    expect(() => validateProjectCreate({ name: 'x'.repeat(121) })).toThrow();
  });
  it('rejects non-object', () => {
    expect(() => validateProjectCreate('string')).toThrow();
  });
});

describe('validateProjectUpdate', () => {
  it('requires expected_revision', () => {
    expect(() => validateProjectUpdate({ name: 'New' })).toThrow();
  });
  it('accepts valid update', () => {
    const r = validateProjectUpdate({ name: 'Updated', expected_revision: 2 });
    expect(r.expected_revision).toBe(2);
  });
});

describe('validateWorkspaceCreate', () => {
  it('accepts valid request', () => {
    const r = validateWorkspaceCreate({ name: 'WS', workspace_type: 'research' });
    expect(r.workspace_type).toBe('research');
  });
  it('rejects invalid workspace type', () => {
    expect(() => validateWorkspaceCreate({ name: 'WS', workspace_type: 'code_exec' })).toThrow();
  });
  it('defaults to general type', () => {
    const r = validateWorkspaceCreate({ name: 'WS' });
    expect(r.workspace_type).toBe('general');
  });
});

describe('validateSelectionRequest', () => {
  it('accepts null selections', () => {
    const r = validateSelectionRequest({ active_project_id: null, active_workspace_id: null, expected_revision: 1 });
    expect(r.active_project_id).toBeNull();
  });
  it('requires expected_revision', () => {
    expect(() => validateSelectionRequest({ active_project_id: null, active_workspace_id: null })).toThrow();
  });
});
