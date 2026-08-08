/**
 * Workspaces responsive contract — Step 27.
 */
import { describe, it, expect } from 'vitest';
import * as fs from 'node:fs';
import * as path from 'node:path';

const ROOT = process.cwd();

describe('Workspaces responsive contract', () => {
  it('workspaces.css uses only design tokens', () => {
    const src = fs.readFileSync(path.join(ROOT, 'src', 'renderer', 'styles', 'workspaces.css'), 'utf8');
    expect(src).not.toMatch(/#[0-9a-fA-F]{3,6}/);
    expect(src).toContain('var(--sov-');
  });

  it('workspaces page has flexWrap in search area', () => {
    const src = fs.readFileSync(path.join(ROOT, 'src', 'renderer', 'workspaces', 'workspaces-page.tsx'), 'utf8');
    expect(src).toContain('flexWrap');
  });

  it('project list uses full-width buttons', () => {
    const src = fs.readFileSync(path.join(ROOT, 'src', 'renderer', 'workspaces', 'project-list-panel.tsx'), 'utf8');
    expect(src).toContain('width: \'100%\'');
  });

  it('no horizontal scrolling styles', () => {
    const src = fs.readFileSync(path.join(ROOT, 'src', 'renderer', 'workspaces', 'workspaces-page.tsx'), 'utf8');
    expect(src).not.toMatch(/overflow.*horizontal|overflow-x.*scroll/i);
  });
});
