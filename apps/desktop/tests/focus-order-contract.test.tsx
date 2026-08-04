/**
 * focus-order-contract.test.tsx
 * Verifies focus order contract — no positive tabindex, skip link, landmark order.
 * Step 18.
 * @vitest-environment jsdom
 */

import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { SkipLink } from '../src/renderer/layout/skip-link.js';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');

// Collect all renderer TypeScript source files to check for positive tabindex
function collectSourceFiles(dir: string, exts = ['.tsx', '.ts']): string[] {
  const files: string[] = [];
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry);
    const stat = statSync(full);
    if (stat.isDirectory() && !entry.startsWith('.') && entry !== 'node_modules') {
      files.push(...collectSourceFiles(full, exts));
    } else if (exts.some((e) => entry.endsWith(e))) {
      files.push(full);
    }
  }
  return files;
}

describe('Focus order contract', () => {
  it('skip link renders with correct href', () => {
    render(<SkipLink />);
    const link = screen.getByText('Skip to main content');
    expect(link.getAttribute('href')).toBe('#main-content');
  });

  it('skip link is an anchor element', () => {
    const { container } = render(<SkipLink />);
    const link = container.querySelector('a[href="#main-content"]');
    expect(link).toBeTruthy();
  });

  it('skip link does not have positive tabindex', () => {
    const { container } = render(<SkipLink />);
    const link = container.querySelector('a');
    const ti = link?.getAttribute('tabindex');
    if (ti !== null && ti !== undefined) {
      expect(parseInt(ti, 10)).toBeLessThanOrEqual(0);
    }
  });

  it('no positive tabindex in renderer source files', () => {
    const srcDir = join(repoRoot, 'apps', 'desktop', 'src', 'renderer');
    const files = collectSourceFiles(srcDir);
    const violations: string[] = [];
    for (const file of files) {
      const content = readFileSync(file, 'utf8');
      // Match tabIndex={1+} or tabindex="1+" in JSX/HTML
      if (/tabIndex=\{[1-9]\d*\}/.test(content) || /tabindex="[1-9]\d*"/.test(content)) {
        violations.push(file.replace(repoRoot, ''));
      }
    }
    expect(violations, `Files with positive tabIndex: ${violations.join(', ')}`).toHaveLength(0);
  });

  it('onboarding dialog uses tabIndex={-1} only for programmatic focus target', () => {
    const src = readFileSync(
      join(repoRoot, 'apps', 'desktop', 'src', 'renderer', 'onboarding', 'onboarding-dialog.tsx'),
      'utf8'
    );
    // tabIndex={-1} is allowed for programmatic focus targets
    expect(src).toContain('tabIndex={-1}');
    // Must not have tabIndex={1} or higher
    expect(src).not.toMatch(/tabIndex=\{[1-9]\d*\}/);
  });

  it('app shell skip link is before sidebar in source order', () => {
    const src = readFileSync(
      join(repoRoot, 'apps', 'desktop', 'src', 'renderer', 'layout', 'app-shell.tsx'),
      'utf8'
    );
    const skipLinkPos = src.indexOf('SkipLink');
    const sidebarPos  = src.indexOf('<Sidebar');
    expect(skipLinkPos).toBeGreaterThan(-1);
    expect(sidebarPos).toBeGreaterThan(-1);
    expect(skipLinkPos).toBeLessThan(sidebarPos);
  });

  it('route announcer is before sidebar in source order', () => {
    const src = readFileSync(
      join(repoRoot, 'apps', 'desktop', 'src', 'renderer', 'layout', 'app-shell.tsx'),
      'utf8'
    );
    const announcerPos = src.indexOf('RouteAnnouncer');
    const sidebarPos   = src.indexOf('<Sidebar');
    expect(announcerPos).toBeGreaterThan(-1);
    expect(sidebarPos).toBeGreaterThan(-1);
    expect(announcerPos).toBeLessThan(sidebarPos);
  });
});
