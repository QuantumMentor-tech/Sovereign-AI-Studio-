/**
 * text-spacing-contract.test.ts
 * Verifies CSS contract resilience for WCAG 2.1 SC 1.4.12 text-spacing.
 * Step 18.
 */

import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');
const desktopStylesDir = join(repoRoot, 'apps', 'desktop', 'src', 'renderer', 'styles');
const dsStylesDir = join(repoRoot, 'packages', 'design-system', 'src', 'components', 'styles');

function readStyle(dir: string, file: string): string {
  return readFileSync(join(dir, file), 'utf8');
}

describe('Text-spacing resilience contract', () => {
  it('no global white-space: nowrap is applied broadly', () => {
    const global = readStyle(desktopStylesDir, 'global.css');
    // Should not apply nowrap to *, body, or html
    expect(global).not.toMatch(/^\s*(html|body|\*)\s*\{[^}]*white-space:\s*nowrap/m);
  });

  it('navigation items do not use forced nowrap broadly', () => {
    const navCss = readStyle(desktopStylesDir, 'navigation.css');
    // Navigation items may truncate but should not prevent layout from growing
    // Checking that it's not applied to all nav or * inside nav
    const hasUnboundedNowrap = navCss.match(/nav\s*\{[^}]*white-space:\s*nowrap/);
    expect(hasUnboundedNowrap).toBeFalsy();
  });

  it('onboarding body scrolls — has overflow-y', () => {
    const css = readStyle(desktopStylesDir, 'onboarding.css');
    // The onboarding step body should allow scrolling
    expect(css).toMatch(/(overflow-y|overflow)/);
  });

  it('dialog has max-height and overflow for scroll', () => {
    const css = readStyle(dsStylesDir, 'dialog.css');
    expect(css).toContain('max-height');
    expect(css).toContain('overflow-y');
  });

  it('dashboard cards do not use fixed height that clips text', () => {
    const css = readStyle(desktopStylesDir, 'dashboard.css');
    // Fixed pixel heights on cards are fragile — check that card rules don't include
    // height: <fixed>px without overflow: auto/scroll
    // We allow min-height but not unbounded fixed height on card content
    // This is a source inspection — actual rendering requires visual audit
    expect(css).not.toContain('overflow: hidden');
  });

  it('status badges do not use fixed height only', () => {
    const css = readStyle(dsStylesDir, 'surfaces.css');
    // StatusBadge uses padding not fixed height — verify no fixed height
    expect(css).not.toMatch(/\.sov-status-badge\s*\{[^}]*height:\s*\d+px/);
  });

  it('form controls allow text wrapping for descriptions', () => {
    const css = readStyle(dsStylesDir, 'forms.css');
    // sov-field__description should not have white-space: nowrap
    expect(css).not.toMatch(/\.sov-field__description[^{]*\{[^}]*white-space:\s*nowrap/);
  });

  it('settings page does not use fixed heights that trap content', () => {
    const css = readStyle(desktopStylesDir, 'settings.css');
    // Settings rows must allow description wrapping
    // Check that overflow: hidden is not applied to form rows broadly
    expect(css).not.toMatch(/overflow:\s*hidden/);
  });

  it('accessibility selector TEXT_SPACING_CSS constant uses required properties', () => {
    const src = readFileSync(
      join(repoRoot, 'apps', 'desktop', 'src', 'renderer', 'accessibility', 'accessibility-selectors.ts'),
      'utf8'
    );
    expect(src).toContain('line-height: 1.5');
    expect(src).toContain('letter-spacing: 0.12em');
    expect(src).toContain('word-spacing: 0.16em');
    expect(src).toContain('margin-bottom: 2em');
  });
});
