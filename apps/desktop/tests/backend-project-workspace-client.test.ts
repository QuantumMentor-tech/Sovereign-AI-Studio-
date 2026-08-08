/**
 * Backend project/workspace client — Step 27.
 */
import { describe, it, expect } from 'vitest';
import { BackendProjectWorkspaceClient } from '../src/main/workspaces/backend-project-workspace-client.js';

describe('BackendProjectWorkspaceClient', () => {
  it('rejects unreachable backend', async () => {
    const client = new BackendProjectWorkspaceClient(1, 'tok');
    await expect(client.listProjects()).rejects.toThrow();
  });

  it('has all 14 operation methods', () => {
    const client = new BackendProjectWorkspaceClient(9999, 'tok');
    const expected = [
      'listProjects', 'createProject', 'getProject', 'updateProject', 'archiveProject', 'restoreProject',
      'listWorkspaces', 'createWorkspace', 'getWorkspace', 'updateWorkspace', 'archiveWorkspace', 'restoreWorkspace',
      'getSelection', 'setSelection',
    ];
    for (const method of expected) {
      expect(typeof (client as any)[method]).toBe('function');
    }
  });

  it('no arbitrary path method', () => {
    const client = new BackendProjectWorkspaceClient(9999, 'tok');
    expect((client as any).request).toBeUndefined();
    expect((client as any).fetch).toBeUndefined();
  });
});
