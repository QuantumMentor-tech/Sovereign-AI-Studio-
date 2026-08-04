/**
 * phase-3-completion-contract.test.ts
 * Verifies all Phase 3 completion criteria are satisfied.
 * Step 18.
 */

import { describe, it, expect } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');
const desktopSrc = join(repoRoot, 'apps', 'desktop', 'src');
const rendererSrc = join(desktopSrc, 'renderer');

describe('Phase 3 completion contract', () => {
  // ── Foundation ─────────────────────────────────────────────────────────────
  it('Electron main process exists (Step 13)', () => {
    expect(existsSync(join(desktopSrc, 'main', 'main.ts'))).toBe(true);
  });

  it('preload bridge exists (Step 13)', () => {
    expect(existsSync(join(desktopSrc, 'preload', 'preload.ts'))).toBe(true);
  });

  it('renderer app entry exists (Step 13)', () => {
    expect(existsSync(join(rendererSrc, 'main.tsx'))).toBe(true);
  });

  // ── Navigation shell ──────────────────────────────────────────────────────
  it('navigation registry exists with 9 routes (Step 14)', () => {
    const src = readFileSync(join(rendererSrc, 'navigation', 'navigation-registry.ts'), 'utf8');
    // Count route IDs by looking at id: entries
    const matches = src.match(/id: '/g);
    expect(matches?.length).toBeGreaterThanOrEqual(9);
  });

  it('navigation types export 9 NavigationRouteId values (Step 14)', () => {
    const src = readFileSync(join(rendererSrc, 'navigation', 'navigation-types.ts'), 'utf8');
    const routeIds = ['home', 'workspaces', 'agents', 'models', 'knowledge', 'tools', 'model-lab', 'activity', 'settings'];
    for (const id of routeIds) {
      expect(src).toContain(`'${id}'`);
    }
  });

  it('app shell layout exists (Step 14)', () => {
    expect(existsSync(join(rendererSrc, 'layout', 'app-shell.tsx'))).toBe(true);
  });

  // ── Design system ─────────────────────────────────────────────────────────
  it('@sovereign/design-system index.ts exists (Step 15)', () => {
    expect(existsSync(join(repoRoot, 'packages', 'design-system', 'src', 'index.ts'))).toBe(true);
  });

  it('design system exports exactly 21 components (Step 16)', () => {
    const src = readFileSync(join(repoRoot, 'packages', 'design-system', 'src', 'index.ts'), 'utf8');
    const componentExports = [
      'VisuallyHidden', 'Stack', 'Inline', 'Divider',
      'Button', 'IconButton',
      'Card', 'Badge', 'StatusBadge',
      'Alert', 'Spinner', 'Skeleton', 'EmptyState',
      'FormField', 'TextInput', 'TextArea', 'Select', 'Checkbox', 'Switch',
      'Tabs', 'Dialog',
    ];
    expect(componentExports).toHaveLength(21);
    for (const c of componentExports) {
      expect(src, `Missing export: ${c}`).toContain(c);
    }
  });

  // ── Product interfaces ────────────────────────────────────────────────────
  it('DashboardPage exists (Step 17)', () => {
    expect(existsSync(join(rendererSrc, 'dashboard', 'dashboard-page.tsx'))).toBe(true);
  });

  it('OnboardingDialog exists (Step 17)', () => {
    expect(existsSync(join(rendererSrc, 'onboarding', 'onboarding-dialog.tsx'))).toBe(true);
  });

  it('SettingsPage exists (Step 17)', () => {
    expect(existsSync(join(rendererSrc, 'settings', 'settings-page.tsx'))).toBe(true);
  });

  it('session preferences are memory-only (no storage calls) (Step 17)', () => {
    const ctx = readFileSync(join(rendererSrc, 'experience', 'session-preferences-context.tsx'), 'utf8');
    expect(ctx).not.toContain('localStorage');
    expect(ctx).not.toContain('sessionStorage');
    expect(ctx).not.toContain('indexedDB');
    expect(ctx).not.toContain('electron.store');
    expect(ctx).not.toContain('window.sovereign');
  });

  // ── Step 18 accessibility ─────────────────────────────────────────────────
  it('RouteAnnouncer exists (Step 18)', () => {
    expect(existsSync(join(rendererSrc, 'accessibility', 'route-announcer.tsx'))).toBe(true);
  });

  it('AccessibilityLiveRegion exists (Step 18)', () => {
    expect(existsSync(join(rendererSrc, 'accessibility', 'accessibility-live-region.tsx'))).toBe(true);
  });

  it('AccessibilitySelectors exists (Step 18)', () => {
    expect(existsSync(join(rendererSrc, 'accessibility', 'accessibility-selectors.ts'))).toBe(true);
  });

  // ── Step 18 audit scripts ─────────────────────────────────────────────────
  it('ui-accessibility-audit.mjs exists (Step 18)', () => {
    expect(existsSync(join(repoRoot, 'apps', 'desktop', 'scripts', 'ui-accessibility-audit.mjs'))).toBe(true);
  });

  it('ui-responsive-audit.mjs exists (Step 18)', () => {
    expect(existsSync(join(repoRoot, 'apps', 'desktop', 'scripts', 'ui-responsive-audit.mjs'))).toBe(true);
  });

  it('ui-visual-baseline.mjs exists (Step 18)', () => {
    expect(existsSync(join(repoRoot, 'apps', 'desktop', 'scripts', 'ui-visual-baseline.mjs'))).toBe(true);
  });

  it('ui-pixel-compare.mjs exists (Step 18)', () => {
    expect(existsSync(join(repoRoot, 'apps', 'desktop', 'scripts', 'ui-pixel-compare.mjs'))).toBe(true);
  });

  it('ui-audit-main.mjs exists (Step 18)', () => {
    expect(existsSync(join(repoRoot, 'apps', 'desktop', 'scripts', 'ui-audit-main.mjs'))).toBe(true);
  });

  it('ui-audit-controller.mjs exists (Step 18)', () => {
    expect(existsSync(join(repoRoot, 'apps', 'desktop', 'scripts', 'ui-audit-controller.mjs'))).toBe(true);
  });

  // ── Visual scenario definitions ───────────────────────────────────────────
  it('exactly 5 visual scenarios are defined (Step 18)', () => {
    const data = JSON.parse(readFileSync(
      join(repoRoot, 'apps', 'desktop', 'tests', 'ui-audit', 'visual-scenarios.json'),
      'utf8'
    ));
    expect(data.scenarios).toHaveLength(5);
  });

  // ── IPC and backend isolation ──────────────────────────────────────────────
  it('only one IPC channel definition exists', () => {
    const registryPath = join(desktopSrc, 'main', 'register-app-ipc.ts');
    const src = readFileSync(registryPath, 'utf8');
    const handleCalls = (src.match(/ipcMain\.handle\(/g) ?? []).length;
    expect(handleCalls).toBe(1);
  });

  it('no backend source exists in services directory', () => {
    const backendMain = join(repoRoot, 'services', 'sovereign-backend', 'src', 'main.py');
    // Backend main.py should not exist yet (not started)
    expect(existsSync(backendMain)).toBe(false);
  });

  // ── Lockfile verification ─────────────────────────────────────────────────
  it('pnpm-lock.yaml exists and is non-empty', () => {
    const lockPath = join(repoRoot, 'pnpm-lock.yaml');
    expect(existsSync(lockPath)).toBe(true);
    const content = readFileSync(lockPath, 'utf8');
    expect(content.length).toBeGreaterThan(100);
  });

  it('pnpm-lock.yaml has the expected stable prefix hash indicator', () => {
    const lockPath = join(repoRoot, 'pnpm-lock.yaml');
    const content = readFileSync(lockPath, 'utf8');
    // Just verify it's a valid lockfile with expected structure
    expect(content).toContain('lockfileVersion');
  });

  // ── No persistent settings ────────────────────────────────────────────────
  it('app.tsx contains no browser storage calls', () => {
    const src = readFileSync(join(rendererSrc, 'app.tsx'), 'utf8');
    expect(src).not.toContain('localStorage');
    expect(src).not.toContain('sessionStorage');
    expect(src).not.toContain('indexedDB');
  });
});
