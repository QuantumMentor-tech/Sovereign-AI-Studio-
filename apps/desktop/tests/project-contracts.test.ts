/**
 * Project contracts — Step 27.
 */
import { describe, it, expect } from 'vitest';
import { isProjectSnapshot, isProjectListResponse } from '../src/shared/project-contracts.js';

describe('project-contracts', () => {
  it('isProjectSnapshot accepts valid', () => {
    expect(isProjectSnapshot({ project_id: 'p1', revision: 1, name: 'Test', description: null, status: 'active', created_at: '', updated_at: '', archived_at: null })).toBe(true);
  });

  it('isProjectSnapshot rejects invalid', () => {
    expect(isProjectSnapshot(null)).toBe(false);
    expect(isProjectSnapshot({ project_id: 'p1' })).toBe(false);
  });

  it('isProjectListResponse accepts valid', () => {
    expect(isProjectListResponse({ projects: [], count: 0 })).toBe(true);
  });

  it('no secret fields in project contracts', async () => {
    const src = await import('../src/shared/project-contracts.js');
    const keys = Object.keys(src);
    expect(JSON.stringify(keys)).not.toContain('secret');
    expect(JSON.stringify(keys)).not.toContain('password');
  });
});
