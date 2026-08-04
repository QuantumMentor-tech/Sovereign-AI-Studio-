/**
 * ui-audit-main.mjs — Electron main-process entry for UI audit runner.
 *
 * Executed through the local Electron binary by ui-audit-controller.mjs.
 * Approved modes: accessibility | responsive | visual
 *
 * Security:
 * - Uses secure web preferences (sandbox, no nodeIntegration, contextIsolation)
 * - Loads only local file:// content
 * - Blocks external navigation
 * - Blocks new windows
 * - Denies permissions
 * - Exits cleanly after each mode
 */

import { app, BrowserWindow, session } from 'electron';
import { join, resolve } from 'node:path';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname } from 'node:path';
import {
  resolveRepoRoot, writeJson, ensureDir, makeFullReadyWaiterScript, withTimeout,
} from './ui-audit-common.mjs';
import { ACCESSIBILITY_AUDIT_SCRIPT, formatAuditReport } from './ui-accessibility-audit.mjs';
import { makeResponsiveAuditScript, formatResponsiveReport } from './ui-responsive-audit.mjs';
import { runVisualScenarios } from './ui-visual-baseline.mjs';

const __dirname = dirname(fileURLToPath(import.meta.url));

// ---------------------------------------------------------------------------
// Argument parsing
// ---------------------------------------------------------------------------

const argv = process.argv.slice(2);
const mode             = argv.find((a) => !a.startsWith('--')) ?? 'accessibility';
const updateBaselines  = argv.includes('--update-baselines');
const verbose          = argv.includes('--verbose');
const scenarioIdx      = argv.indexOf('--scenario');
const scenarioFilter   = scenarioIdx !== -1 ? argv[scenarioIdx + 1] : null;

const APPROVED_MODES = new Set(['accessibility', 'responsive', 'visual']);
if (!APPROVED_MODES.has(mode)) {
  console.error(`[audit-main] Invalid mode: ${mode}. Approved: ${[...APPROVED_MODES].join(', ')}`);
  process.exit(1);
}

// ---------------------------------------------------------------------------
// Repository and build paths
// ---------------------------------------------------------------------------

const repoRoot   = resolveRepoRoot();
const rendererDir = join(repoRoot, 'apps', 'desktop', 'dist', 'renderer');
const rendererIndex = join(rendererDir, 'index.html');

if (!existsSync(rendererIndex)) {
  console.error(`[audit-main] Production build not found at: ${rendererIndex}`);
  console.error('[audit-main] Run: pnpm build:desktop');
  process.exit(1);
}

const rendererUrl = `file://${rendererIndex.replace(/\\/g, '/')}`;

// ---------------------------------------------------------------------------
// Electron app startup
// ---------------------------------------------------------------------------

app.commandLine.appendSwitch('disable-gpu');
app.commandLine.appendSwitch('disable-software-rasterizer');

app.on('ready', async () => {
  // Block all outgoing network requests in the default session
  session.defaultSession.webRequest.onBeforeRequest((details, callback) => {
    const url = details.url;
    if (url.startsWith('file://') || url.startsWith('devtools://')) {
      callback({ cancel: false });
    } else {
      if (verbose) console.log(`[audit-main] Blocked external request: ${url}`);
      callback({ cancel: true });
    }
  });

  // Create audit BrowserWindow
  const win = new BrowserWindow({
    width: 1280,
    height: 800,
    show: false,   // hidden/off-screen
    frame: false,
    webPreferences: {
      sandbox: true,
      nodeIntegration: false,
      contextIsolation: true,
      webSecurity: true,
      allowRunningInsecureContent: false,
      // No preload for audit — audit uses renderer only
    },
  });

  // Block external navigation
  win.webContents.on('will-navigate', (e, url) => {
    if (!url.startsWith('file://') && !url.startsWith('devtools://')) {
      e.preventDefault();
      if (verbose) console.log(`[audit-main] Blocked navigation to: ${url}`);
    }
  });

  // Block new windows
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));

  // Deny all permission requests
  session.defaultSession.setPermissionRequestHandler((_wc, _perm, cb) => cb(false));

  let exitCode = 0;

  try {
    await win.loadURL(rendererUrl);

    // Wait for app ready
    try {
      await withTimeout(
        win.webContents.executeJavaScript(makeFullReadyWaiterScript(20000)),
        22000,
        'app-ready'
      );
    } catch (e) {
      console.warn('[audit-main] App ready timeout — proceeding with caution:', e.message);
    }

    // Run the requested audit
    if (mode === 'accessibility') {
      exitCode = await runAccessibilityAudit(win, repoRoot, verbose);
    } else if (mode === 'responsive') {
      exitCode = await runResponsiveAudit(win, repoRoot, verbose);
    } else if (mode === 'visual') {
      exitCode = await runVisualAudit(win, repoRoot, updateBaselines, scenarioFilter, verbose);
    }

  } catch (err) {
    console.error('[audit-main] Fatal error:', err);
    exitCode = 1;
  } finally {
    win.destroy();
    app.quit();
    process.exitCode = exitCode;
  }
});

app.on('window-all-closed', () => app.quit());

// ---------------------------------------------------------------------------
// Audit implementations
// ---------------------------------------------------------------------------

async function runAccessibilityAudit(win, repoRoot, verbose) {
  const result = await win.webContents.executeJavaScript(ACCESSIBILITY_AUDIT_SCRIPT);
  const report = formatAuditReport(result, 'home');

  const outDir = join(repoRoot, 'apps', 'desktop', 'test-results', 'accessibility');
  ensureDir(outDir);
  writeJson(join(outDir, 'accessibility-report.json'), report);

  if (verbose || result.errorCount > 0) {
    console.log(`[a11y] Errors: ${result.errorCount}, Warnings: ${report.warning_count}`);
    result.findings.filter((f) => f.severity === 'error').forEach((f) => {
      console.error(`  [error] ${f.rule_id}: ${f.message}`);
    });
    result.findings.filter((f) => f.severity === 'warning').forEach((f) => {
      console.warn(`  [warn ] ${f.rule_id}: ${f.message}`);
    });
  }

  console.log(`[a11y] ${result.passed ? 'PASSED' : 'FAILED'} — ${result.errorCount} errors`);
  return result.passed ? 0 : 1;
}

async function runResponsiveAudit(win, repoRoot, verbose) {
  const matrixPath = join(repoRoot, 'apps', 'desktop', 'tests', 'ui-audit', 'responsive-matrix.json');
  const matrix = JSON.parse(require('fs').readFileSync(matrixPath, 'utf8'));
  const outDir = join(repoRoot, 'apps', 'desktop', 'test-results', 'responsive');
  ensureDir(outDir);

  let allPassed = true;
  const reports = [];

  for (const scenario of matrix.scenarios) {
    win.setSize(scenario.viewport.width, scenario.viewport.height);
    await new Promise((r) => setTimeout(r, 200));

    const script = makeResponsiveAuditScript(scenario.viewport.width, scenario.viewport.height);
    const result = await win.webContents.executeJavaScript(script);
    const report = formatResponsiveReport(result, scenario.viewport, scenario.zoom_factor ?? 1, scenario.route ?? 'home');

    reports.push({ scenario: scenario.id, ...report });
    if (!result.passed) allPassed = false;

    if (verbose || result.errorCount > 0) {
      console.log(`[responsive] ${scenario.id}: errors=${result.errorCount}, warnings=${result.warningCount}`);
    }
  }

  writeJson(join(outDir, 'responsive-report.json'), { schema_version: '1.0', scenarios: reports });
  console.log(`[responsive] ${allPassed ? 'PASSED' : 'FAILED'}`);
  return allPassed ? 0 : 1;
}

async function runVisualAudit(win, repoRoot, updateBaselines, scenarioFilter, verbose) {
  const { passed, results } = await runVisualScenarios(win, repoRoot, updateBaselines, scenarioFilter, verbose);
  const outDir = join(repoRoot, 'apps', 'desktop', 'test-results', 'visual');
  ensureDir(outDir);
  writeJson(join(outDir, 'visual-report.json'), { schema_version: '1.0', update_mode: updateBaselines, results });
  console.log(`[visual] ${passed ? 'PASSED' : 'FAILED'}`);
  return passed ? 0 : 1;
}
