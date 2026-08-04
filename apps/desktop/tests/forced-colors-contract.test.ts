/**
 * forced-colors-contract.test.ts
 * Verifies that forced-colors CSS support is present across design system and desktop styles.
 * Step 18.
 */

import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');
const dsStylesDir = join(repoRoot, 'packages', 'design-system', 'src', 'components', 'styles');
const desktopStylesDir = join(repoRoot, 'apps', 'desktop', 'src', 'renderer', 'styles');

function readStyle(dir: string, file: string): string {
  return readFileSync(join(dir, file), 'utf8');
}

describe('Forced-colors CSS contract', () => {
  it('actions.css contains forced-colors media query', () => {
    const css = readStyle(dsStylesDir, 'actions.css');
    expect(css).toContain('forced-colors: active');
  });

  it('actions.css includes focus treatment for buttons in forced colors', () => {
    const css = readStyle(dsStylesDir, 'actions.css');
    expect(css).toContain('focus-visible');
    expect(css).toContain('forced-colors: active');
  });

  it('actions.css includes button boundary treatment', () => {
    const css = readStyle(dsStylesDir, 'actions.css');
    expect(css).toContain('ButtonFace');
    expect(css).toContain('ButtonText');
  });

  it('forms.css contains forced-colors support', () => {
    const css = readStyle(dsStylesDir, 'forms.css');
    expect(css).toContain('forced-colors: active');
    expect(css).toContain('ButtonText');
    expect(css).toContain('Field');
  });

  it('dialog.css contains forced-colors support for boundary', () => {
    const css = readStyle(dsStylesDir, 'dialog.css');
    expect(css).toContain('forced-colors: active');
    expect(css).toContain('Canvas');
  });

  it('tabs.css contains forced-colors for selection state', () => {
    const css = readStyle(dsStylesDir, 'tabs.css');
    expect(css).toContain('forced-colors: active');
    expect(css).toContain('Highlight');
  });

  it('surfaces.css contains forced-colors for status badges', () => {
    const css = readStyle(dsStylesDir, 'surfaces.css');
    expect(css).toContain('forced-colors: active');
    expect(css).toContain('CanvasText');
  });

  it('feedback.css contains forced-colors for alerts', () => {
    const css = readStyle(dsStylesDir, 'feedback.css');
    expect(css).toContain('forced-colors: active');
    expect(css).toContain('Canvas');
  });

  it('global.css does NOT disable forced-color-adjust globally', () => {
    const css = readStyle(desktopStylesDir, 'global.css');
    // Ensure it doesn't blanket-disable forced-color-adjust on *
    expect(css).not.toMatch(/^\s*\*\s*\{[^}]*forced-color-adjust:\s*none/m);
  });

  it('global.css does NOT hide scrollbars globally', () => {
    const css = readStyle(desktopStylesDir, 'global.css');
    // Should not have display: none on scrollbar for all elements globally
    expect(css).not.toMatch(/^\s*\*::-webkit-scrollbar\s*\{[^}]*display:\s*none/m);
  });

  it('global.css contains forced-colors media query with focus treatment', () => {
    const css = readStyle(desktopStylesDir, 'global.css');
    expect(css).toContain('forced-colors: active');
    expect(css).toContain('Highlight');
  });

  it('active navigation state in forced-colors uses non-background indicator', () => {
    // Multiple files contain the active state in forced-colors
    const appShellCss = readStyle(desktopStylesDir, 'app-shell.css');
    const navCss = readStyle(desktopStylesDir, 'navigation.css');
    const combined = appShellCss + navCss;
    expect(combined).toContain('forced-colors: active');
    expect(combined).toContain('Highlight');
  });
});
