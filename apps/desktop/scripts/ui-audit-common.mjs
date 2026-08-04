/**
 * ui-audit-common.mjs — shared utilities for the UI audit system.
 *
 * No external dependencies. Uses Node standard-library APIs only.
 * Do NOT provide generic shell execution.
 */

import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { resolve, join, dirname, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { arch, platform } from 'node:process';

const __dirname = dirname(fileURLToPath(import.meta.url));

// ---------------------------------------------------------------------------
// Repository root
// ---------------------------------------------------------------------------

/**
 * Resolve the repository root by walking up to find package.json with
 * the sovereign workspace name.
 */
export function resolveRepoRoot() {
  let dir = resolve(__dirname, '..');
  for (let i = 0; i < 10; i++) {
    const pkgPath = join(dir, 'package.json');
    if (existsSync(pkgPath)) {
      try {
        const pkg = JSON.parse(readFileSync(pkgPath, 'utf8'));
        if (pkg.name === 'sovereign-ai-studio') return dir;
      } catch { /* continue */ }
    }
    const parent = resolve(dir, '..');
    if (parent === dir) break;
    dir = parent;
  }
  // Fallback: look two levels up from scripts/
  return resolve(__dirname, '../../../');
}

// ---------------------------------------------------------------------------
// Platform and architecture
// ---------------------------------------------------------------------------

export function getPlatformKey() {
  return `${platform()}-${arch()}`;
}

export function getPlatform() { return platform(); }
export function getArch()     { return arch(); }

// ---------------------------------------------------------------------------
// JSON read / write
// ---------------------------------------------------------------------------

export function readJson(filePath) {
  const abs = resolve(filePath);
  return JSON.parse(readFileSync(abs, 'utf8'));
}

export function writeJson(filePath, data) {
  const abs = resolve(filePath);
  ensureDir(dirname(abs));
  writeFileSync(abs, JSON.stringify(data, null, 2) + '\n', 'utf8');
}

// ---------------------------------------------------------------------------
// Directory creation
// ---------------------------------------------------------------------------

export function ensureDir(dirPath) {
  if (!existsSync(dirPath)) {
    mkdirSync(dirPath, { recursive: true });
  }
}

// ---------------------------------------------------------------------------
// SHA-256 hashing
// ---------------------------------------------------------------------------

export function sha256File(filePath) {
  const abs = resolve(filePath);
  const buf = readFileSync(abs);
  return createHash('sha256').update(buf).digest('hex');
}

export function sha256Buffer(buf) {
  return createHash('sha256').update(buf).digest('hex');
}

// ---------------------------------------------------------------------------
// Safe path resolution
// ---------------------------------------------------------------------------

/**
 * Resolve a path safely within a base directory.
 * Throws if the resolved path escapes the base.
 */
export function safeResolvePath(base, ...parts) {
  const resolved = resolve(base, ...parts);
  const rel = relative(base, resolved);
  if (rel.startsWith('..') || resolve(rel) === resolve('/')) {
    throw new Error(`Path escapes base directory: ${resolved}`);
  }
  return resolved;
}

// ---------------------------------------------------------------------------
// Timeout handling
// ---------------------------------------------------------------------------

export function withTimeout(promise, ms, label = 'operation') {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`Timeout: ${label} exceeded ${ms}ms`)), ms);
    promise.then(
      (v) => { clearTimeout(timer); resolve(v); },
      (e) => { clearTimeout(timer); reject(e); }
    );
  });
}

// ---------------------------------------------------------------------------
// Stable sort
// ---------------------------------------------------------------------------

export function stableSort(arr, compareFn) {
  return [...arr].sort(compareFn);
}

// ---------------------------------------------------------------------------
// Scenario validation
// ---------------------------------------------------------------------------

const VALID_SCENARIO_IDS = new Set([
  'dashboard-expanded',
  'dashboard-compact',
  'settings-general',
  'onboarding-preferences',
  'models-placeholder',
]);

export function isValidScenarioId(id) {
  return VALID_SCENARIO_IDS.has(id);
}

export function getApprovedScenarioIds() {
  return [...VALID_SCENARIO_IDS];
}

// ---------------------------------------------------------------------------
// Report serialization
// ---------------------------------------------------------------------------

export function serializeReport(report) {
  return JSON.stringify(report, null, 2) + '\n';
}

// ---------------------------------------------------------------------------
// External URL blocking
// ---------------------------------------------------------------------------

const BLOCKED_URL_PATTERNS = [
  /^https?:\/\//i,
  /^ftp:\/\//i,
  /^ws:\/\//i,
  /^wss:\/\//i,
];

export function isExternalUrl(url) {
  return BLOCKED_URL_PATTERNS.some((p) => p.test(url));
}

export function assertNoExternalUrl(url, context = '') {
  if (isExternalUrl(url)) {
    throw new Error(`External URL blocked in ${context}: ${url}`);
  }
}

// ---------------------------------------------------------------------------
// Application-ready waiting (renderer side — injected as string)
// ---------------------------------------------------------------------------

/**
 * Returns a JS string to be evaluated in the renderer context.
 * Waits for data-sov-app-ready="true" on the document element.
 */
export function makeAppReadyWaiterScript(timeoutMs = 15000) {
  return `
    (function() {
      return new Promise((resolve, reject) => {
        const deadline = Date.now() + ${timeoutMs};
        function check() {
          if (document.documentElement.getAttribute('data-sov-app-ready') === 'true') {
            resolve(true);
            return;
          }
          if (Date.now() > deadline) {
            reject(new Error('App ready marker not found within timeout'));
            return;
          }
          requestAnimationFrame(check);
        }
        check();
      });
    })()
  `;
}

/**
 * Returns a JS string that waits for document.fonts.ready then app-ready.
 */
export function makeFullReadyWaiterScript(timeoutMs = 20000) {
  return `
    (function() {
      return Promise.all([
        document.fonts.ready,
        new Promise((resolve, reject) => {
          const deadline = Date.now() + ${timeoutMs};
          function check() {
            if (document.documentElement.getAttribute('data-sov-app-ready') === 'true') {
              resolve(true);
              return;
            }
            if (Date.now() > deadline) {
              reject(new Error('App ready marker not found within timeout'));
              return;
            }
            requestAnimationFrame(check);
          }
          check();
        })
      ]).then(() => true);
    })()
  `;
}
