/**
 * Build verification utility — confirms expected output files exist and are non-empty.
 * This is a foundation integrity check only; full security verification
 * requires additional tooling and manual review.
 */

import { readFile, stat } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const distRoot = resolve(__dirname, '..', 'dist');

const required = [
  { path: 'main/main.js',        label: 'Main process' },
  { path: 'preload/preload.cjs', label: 'Preload script' },
  { path: 'renderer/index.html', label: 'Renderer HTML' },
];

let allOk = true;

for (const { path: rel, label } of required) {
  const full = resolve(distRoot, rel);
  try {
    const info = await stat(full);
    if (info.size === 0) {
      console.error(`[verify-build] FAIL: ${label} exists but is empty: ${rel}`);
      allOk = false;
    } else {
      console.log(`[verify-build] OK: ${label} (${info.size} bytes) — ${rel}`);
    }
  } catch {
    console.error(`[verify-build] FAIL: ${label} not found: ${rel}`);
    allOk = false;
  }
}

// Verify renderer HTML does not reference external scripts or stylesheets
const htmlPath = resolve(distRoot, 'renderer', 'index.html');
try {
  const html = await readFile(htmlPath, 'utf8');
  const externalScriptPattern = /src=["']https?:\/\//gi;
  const externalStylePattern = /href=["']https?:\/\//gi;

  if (externalScriptPattern.test(html)) {
    console.error('[verify-build] FAIL: Renderer HTML references external scripts.');
    allOk = false;
  } else {
    console.log('[verify-build] OK: No external script references in renderer HTML.');
  }

  if (externalStylePattern.test(html)) {
    console.error('[verify-build] FAIL: Renderer HTML references external stylesheets.');
    allOk = false;
  } else {
    console.log('[verify-build] OK: No external stylesheet references in renderer HTML.');
  }

  // Verify no obvious backend URL or API key is embedded
  const suspiciousPatterns = [
    /localhost:\d{4,5}\/(api|backend|health)/i,
    /0\.0\.0\.0/,
    /sk-[A-Za-z0-9]{20,}/,
  ];
  for (const pattern of suspiciousPatterns) {
    if (pattern.test(html)) {
      console.error(`[verify-build] WARN: Suspicious pattern in renderer HTML: ${pattern}`);
    }
  }
} catch {
  if (allOk) {
    console.log('[verify-build] Note: Renderer HTML check skipped (file not found during partial check).');
  }
}

if (!allOk) {
  console.error('\n[verify-build] Build verification FAILED. Run pnpm build first.');
  process.exit(1);
}

console.log('\n[verify-build] All build verification checks passed.');
