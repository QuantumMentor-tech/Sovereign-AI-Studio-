/**
 * Layout contract tests — static source inspection.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const root = resolve(__dirname, '..');

function readSrc(...parts: string[]): string {
  return readFileSync(resolve(root, 'src', ...parts), 'utf8');
}

describe('Layout security contracts', () => {
  it('native frame remains enabled in main source', () => {
    const main = readSrc('main', 'create-main-window.ts');
    expect(main).toContain('frame: true');
  });

  it('no frameless window logic exists', () => {
    const main = readSrc('main', 'create-main-window.ts');
    expect(main).not.toContain('frame: false');
    expect(main).not.toContain('titleBarStyle');
  });

  it('minimum width is at least 900', () => {
    const main = readSrc('main', 'create-main-window.ts');
    expect(main).toContain('minWidth: 900');
  });

  it('minimum height is at least 600', () => {
    const main = readSrc('main', 'create-main-window.ts');
    expect(main).toContain('minHeight: 600');
  });
});

describe('Layout CSS contracts', () => {
  it('sidebar CSS includes independent overflow behavior', () => {
    const sidebar = readSrc('renderer', 'layout', 'sidebar.tsx');
    expect(sidebar).toContain('overflowY');
  });

  it('content viewport includes overflow handling', () => {
    const viewport = readSrc('renderer', 'layout', 'content-viewport.tsx');
    expect(viewport).toContain('overflowY');
  });

  it('navigation icons use currentColor', () => {
    const icons = readSrc('renderer', 'icons', 'navigation-icons.tsx');
    expect(icons).toContain('currentColor');
    expect(icons).not.toMatch(/fill=["']#000000["']/);
    expect(icons).not.toMatch(/fill=["']black["']/);
  });

  it('no external stylesheet URL is used in renderer HTML', () => {
    const html = readSrc('renderer', 'index.html');
    expect(html).not.toMatch(/href=["']https?:\/\//i);
  });
});

describe('Layout no-router contract', () => {
  it('app-shell does not import a routing library', () => {
    const shell = readSrc('renderer', 'layout', 'app-shell.tsx');
    expect(shell).not.toContain('react-router');
    expect(shell).not.toContain('tanstack');
  });

  it('no new IPC channel appears in preload', () => {
    const preload = readSrc('preload', 'preload.ts');
    const channelMatches = preload.match(/invoke\(IpcChannels\.\w+/g) ?? [];
    expect(channelMatches).toHaveLength(1);
  });
});
