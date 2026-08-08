/**
 * Workspaces secret leak prevention — Step 27.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();
const MAIN_WS = path.join(ROOT, 'src', 'main', 'workspaces');
const RENDERER_WS = path.join(ROOT, 'src', 'renderer', 'workspaces');
const SHARED = path.join(ROOT, 'src', 'shared');

function read(p: string): string { return fs.readFileSync(p, 'utf8'); }

describe('Workspaces secret leak prevention', () => {
  it('project-contracts.ts has no filesystem path fields', () => {
    const src = read(path.join(SHARED, 'project-contracts.ts'));
    expect(src).not.toMatch(/file_path|directory|git_url|repo_path/i);
  });

  it('workspace-contracts.ts has no filesystem fields', () => {
    const src = read(path.join(SHARED, 'workspace-contracts.ts'));
    expect(src).not.toMatch(/file_path|directory|git_url|clone/i);
  });

  it('backend-project-workspace-client uses Bearer auth only', () => {
    const src = read(path.join(MAIN_WS, 'backend-project-workspace-client.ts'));
    expect(src).toContain('Authorization');
    expect(src).not.toMatch(/\?.*token=|token.*query/i);
  });

  it('workspace-context.tsx has no localStorage', () => {
    const src = read(path.join(RENDERER_WS, 'workspace-context.tsx'));
    expect(src).not.toMatch(/localStorage|sessionStorage|indexedDB/i);
  });

  it('project-workspace-ipc validates all inputs before forwarding', () => {
    const src = read(path.join(MAIN_WS, 'project-workspace-ipc.ts'));
    expect(src).toContain('validateProjectCreate');
    expect(src).toContain('validateWorkspaceCreate');
  });

  it('workspace-form has no git or shell fields', () => {
    const src = read(path.join(RENDERER_WS, 'workspace-form.tsx'));
    expect(src).not.toMatch(/git|subprocess|shell|terminal/i);
  });
});
