/**
 * Dark theme contract tests.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const dsRoot = resolve(__dirname, '..', '..', '..', 'packages', 'design-system', 'src');
const desktopRoot = resolve(__dirname, '..', 'src', 'renderer');

function readCss(path: string): string {
  return readFileSync(path, 'utf8');
}

describe('Dark theme application', () => {
  it('index.html applies data-theme="dark"', () => {
    const html = readCss(resolve(desktopRoot, 'index.html'));
    expect(html).toContain('data-theme="dark"');
  });

  it('index.html sets dark startup background', () => {
    const html = readCss(resolve(desktopRoot, 'index.html'));
    expect(html).toContain('050A12');
  });

  it('dark.css applies color-scheme: dark', () => {
    const darkCss = readCss(resolve(dsRoot, 'themes', 'dark.css'));
    expect(darkCss).toContain('color-scheme: dark');
  });

  it('dark.css selects [data-theme="dark"]', () => {
    const darkCss = readCss(resolve(dsRoot, 'themes', 'dark.css'));
    expect(darkCss).toContain('[data-theme="dark"]');
  });

  it('global.css applies color-scheme: dark', () => {
    const globalCss = readCss(resolve(desktopRoot, 'styles', 'global.css'));
    expect(globalCss).toContain('color-scheme: dark');
  });

  it('canvas token exists in semantic CSS', () => {
    const semCss = readCss(resolve(dsRoot, 'tokens', 'semantic.css'));
    expect(semCss).toContain('--sov-color-canvas');
  });

  it('raised surface token exists', () => {
    const semCss = readCss(resolve(dsRoot, 'tokens', 'semantic.css'));
    expect(semCss).toContain('--sov-color-surface-raised');
  });

  it('primary text token exists', () => {
    const semCss = readCss(resolve(dsRoot, 'tokens', 'semantic.css'));
    expect(semCss).toContain('--sov-color-text-primary');
  });

  it('secondary text token exists', () => {
    const semCss = readCss(resolve(dsRoot, 'tokens', 'semantic.css'));
    expect(semCss).toContain('--sov-color-text-secondary');
  });

  it('focus token exists', () => {
    const semCss = readCss(resolve(dsRoot, 'tokens', 'semantic.css'));
    expect(semCss).toContain('--sov-color-focus-ring');
  });

  it('accent token exists', () => {
    const semCss = readCss(resolve(dsRoot, 'tokens', 'semantic.css'));
    expect(semCss).toContain('--sov-color-accent-primary');
  });

  it('success status token exists', () => {
    const semCss = readCss(resolve(dsRoot, 'tokens', 'semantic.css'));
    expect(semCss).toContain('--sov-color-success-text');
  });

  it('warning status token exists', () => {
    const semCss = readCss(resolve(dsRoot, 'tokens', 'semantic.css'));
    expect(semCss).toContain('--sov-color-warning-text');
  });

  it('danger status token exists', () => {
    const semCss = readCss(resolve(dsRoot, 'tokens', 'semantic.css'));
    expect(semCss).toContain('--sov-color-danger-text');
  });

  it('no theme-switching logic exists in renderer', () => {
    const mainTsx = readCss(resolve(desktopRoot, 'main.tsx'));
    expect(mainTsx).not.toContain('localStorage.getItem');
    expect(mainTsx).not.toContain('theme-switch');
    expect(mainTsx).not.toContain('toggleTheme');
  });
});
