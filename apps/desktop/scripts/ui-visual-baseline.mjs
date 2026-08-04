/**
 * ui-visual-baseline.mjs — deterministic screenshot capture and baseline comparison.
 *
 * Responsibilities:
 * - Load approved visual scenarios
 * - Configure each scenario
 * - Wait for stable UI
 * - Capture BrowserWindow content
 * - Compare via pixel-comparison module
 * - Save result JSON
 * - Save difference image on failure
 * - Update baselines only with explicit --update-baselines flag
 * - Never contact the network
 *
 * Runs inside the Electron main process (ui-audit-main.mjs).
 */

import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { nativeImage } from 'electron';
import { ensureDir, sha256Buffer, getPlatformKey, makeFullReadyWaiterScript, writeJson } from './ui-audit-common.mjs';
import { compareImages, DEFAULT_THRESHOLDS, createDiffImage } from './ui-pixel-compare.mjs';

// ---------------------------------------------------------------------------
// Paths
// ---------------------------------------------------------------------------

export function getBaselineDir(repoRoot, platformKey) {
  return join(repoRoot, 'apps', 'desktop', 'tests', 'visual', 'baselines', platformKey);
}

export function getTestResultsDir(repoRoot) {
  return join(repoRoot, 'apps', 'desktop', 'test-results', 'visual');
}

// ---------------------------------------------------------------------------
// Scenario configuration
// ---------------------------------------------------------------------------

/**
 * Load visual scenarios from the JSON definition file.
 */
export function loadVisualScenarios(repoRoot) {
  const scenariosPath = join(repoRoot, 'apps', 'desktop', 'tests', 'ui-audit', 'visual-scenarios.json');
  const raw = JSON.parse(readFileSync(scenariosPath, 'utf8'));
  return raw.scenarios;
}

// ---------------------------------------------------------------------------
// Navigation script helpers
// ---------------------------------------------------------------------------

function makeNavigateScript(routeId) {
  // Trigger navigation by dispatching a custom event that the app shell listens to,
  // OR by directly clicking the nav button with data-sov-nav-item.
  return `
    (function() {
      const btn = document.querySelector('[data-sov-nav-item="${routeId}"]');
      if (btn) { btn.click(); return true; }
      return false;
    })()
  `;
}

function makeOpenOnboardingScript() {
  return `
    (function() {
      const btn = document.querySelector('[data-sov-action="start-onboarding"]');
      if (btn) { btn.click(); return true; }
      return false;
    })()
  `;
}

function makeNavigateToStepScript(stepId) {
  return `
    (function() {
      // Navigate to a specific onboarding step by clicking Next multiple times
      // This is a best-effort — production scenario uses the 'interface' step
      return true;
    })()
  `;
}

function makeSetDensityScript(density) {
  return `
    (function() {
      document.documentElement.setAttribute('data-density', '${density}');
      return true;
    })()
  `;
}

function makeReducedMotionScript() {
  return `
    (function() {
      document.documentElement.setAttribute('data-motion', 'reduced');
      return true;
    })()
  `;
}

function makeHideCaretScript() {
  return `
    (function() {
      const style = document.createElement('style');
      style.id = 'sov-audit-hide-caret';
      style.textContent = '* { caret-color: transparent !important; }';
      document.head.appendChild(style);
      return true;
    })()
  `;
}

function makeWaitForIdleScript() {
  return `
    (function() {
      return new Promise((resolve) => {
        if ('requestIdleCallback' in window) {
          requestIdleCallback(() => resolve(true), { timeout: 2000 });
        } else {
          setTimeout(() => resolve(true), 300);
        }
      });
    })()
  `;
}

// ---------------------------------------------------------------------------
// Main capture function
// ---------------------------------------------------------------------------

/**
 * Run visual scenarios on a given BrowserWindow.
 *
 * @param {BrowserWindow} win
 * @param {string} repoRoot
 * @param {boolean} updateBaselines
 * @param {string|null} scenarioFilter — only run this scenario if provided
 * @param {boolean} verbose
 * @returns {Promise<{passed: boolean, results: Array}>}
 */
export async function runVisualScenarios(win, repoRoot, updateBaselines, scenarioFilter, verbose) {
  const platformKey = getPlatformKey();
  const baselineDir = getBaselineDir(repoRoot, platformKey);
  const testResultsDir = getTestResultsDir(repoRoot);
  const scenarios = loadVisualScenarios(repoRoot);

  const overallResults = [];
  let allPassed = true;

  for (const scenario of scenarios) {
    if (scenarioFilter && scenario.id !== scenarioFilter) continue;

    if (verbose) console.log(`[visual] Running scenario: ${scenario.id}`);

    const scenarioResultDir = join(testResultsDir, scenario.id);

    try {
      // 1. Set viewport
      const { width, height } = scenario.viewport;
      win.setSize(width, height);

      // 2. Navigate to route
      await win.webContents.executeJavaScript(makeReducedMotionScript());
      await win.webContents.executeJavaScript(makeHideCaretScript());

      if (scenario.route !== 'home') {
        await win.webContents.executeJavaScript(makeNavigateScript(scenario.route));
      }

      // 3. Apply density
      if (scenario.density) {
        await win.webContents.executeJavaScript(makeSetDensityScript(scenario.density));
      }

      // 4. Open dialog if required
      if (scenario.onboarding_open) {
        await win.webContents.executeJavaScript(makeOpenOnboardingScript());
        await new Promise((r) => setTimeout(r, 200));
      }

      // 5. Wait for stable UI
      await win.webContents.executeJavaScript(makeFullReadyWaiterScript());
      await win.webContents.executeJavaScript(makeWaitForIdleScript());
      await new Promise((r) => setTimeout(r, 100));

      // 6. Capture screenshot
      const image = await win.webContents.capturePage();
      const actualBuffer = image.toPNG();

      const baselinePath = join(baselineDir, `${scenario.id}.png`);
      const actualPath   = updateBaselines
        ? baselinePath
        : join(scenarioResultDir, 'actual.png');

      if (updateBaselines) {
        ensureDir(baselineDir);
        writeFileSync(baselinePath, actualBuffer);
        if (verbose) console.log(`[visual] Baseline updated: ${scenario.id}`);
        overallResults.push({ scenario: scenario.id, result: 'baseline-updated', passed: true });
        continue;
      }

      // 7. Compare
      if (!existsSync(baselinePath)) {
        if (verbose) console.log(`[visual] MISSING baseline for: ${scenario.id}`);
        overallResults.push({
          scenario: scenario.id,
          result: 'missing-baseline',
          passed: false,
          message: `No baseline found at ${baselinePath}. Run with --update-baselines to create.`,
        });
        allPassed = false;
        continue;
      }

      // Write actual for comparison
      ensureDir(scenarioResultDir);
      writeFileSync(actualPath, actualBuffer);

      const cmp = compareImages(baselinePath, actualPath, DEFAULT_THRESHOLDS);

      const resultEntry = {
        scenario: scenario.id,
        result: cmp.passed ? 'passed' : 'failed',
        passed: cmp.passed,
        changedPixelRatio: cmp.changedPixelRatio,
        avgNormalizedDiff: cmp.avgNormalizedDiff,
        maxObservedChannelDiff: cmp.maxObservedChannelDiff,
        dimensions: { width: cmp.width, height: cmp.height },
        failureReason: cmp.failureReason || null,
      };

      if (!cmp.passed) {
        allPassed = false;
        // Write diff artifacts
        const diffImage = createDiffImage(cmp.diffBitmapBuffer, cmp.width, cmp.height);
        writeFileSync(join(scenarioResultDir, 'difference.png'), diffImage.toPNG());
        writeFileSync(join(scenarioResultDir, 'expected.png'), readFileSync(baselinePath));
        writeJson(join(scenarioResultDir, 'result.json'), resultEntry);
        if (verbose) console.log(`[visual] FAILED: ${scenario.id} — ${cmp.failureReason}`);
      } else {
        if (verbose) console.log(`[visual] PASSED: ${scenario.id}`);
      }

      overallResults.push(resultEntry);

    } catch (err) {
      allPassed = false;
      overallResults.push({
        scenario: scenario.id,
        result: 'error',
        passed: false,
        message: String(err?.message ?? err),
      });
      if (verbose) console.error(`[visual] ERROR in scenario ${scenario.id}:`, err);
    }
  }

  return { passed: allPassed, results: overallResults };
}
