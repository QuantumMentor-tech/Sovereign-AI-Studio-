/**
 * renderer-backend-boundary.test.ts — Step 20
 * Verifies the renderer does not contain direct backend HTTP access patterns.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const repoRoot = resolve(__dirname, '../../..');
const rendererSrc = join(repoRoot, 'apps', 'desktop', 'src', 'renderer');

function collectFiles(dir: string): string[] {
  const files: string[] = [];
  for (const entry of readdirSync(dir)) {
    const full = join(dir, entry);
    if (statSync(full).isDirectory()) {
      files.push(...collectFiles(full));
    } else if (entry.endsWith('.ts') || entry.endsWith('.tsx')) {
      files.push(full);
    }
  }
  return files;
}

describe('Renderer backend boundary', () => {
  const rendererFiles = collectFiles(rendererSrc);

  it('renderer source files exist', () => {
    expect(rendererFiles.length).toBeGreaterThan(0);
  });

  it('no renderer file uses fetch() to call backend', () => {
    const violations: string[] = [];
    for (const file of rendererFiles) {
      const src = readFileSync(file, 'utf8');
      if (src.includes('fetch(') && (src.includes('127.0.0.1') || src.includes('localhost') || src.includes('/api/v1'))) {
        violations.push(file);
      }
    }
    expect(violations, `Files with fetch+backend URL: ${violations.join(', ')}`).toHaveLength(0);
  });

  it('no renderer file uses XMLHttpRequest', () => {
    const violations = rendererFiles.filter(f => readFileSync(f, 'utf8').includes('XMLHttpRequest'));
    expect(violations, `Files with XMLHttpRequest: ${violations.join(', ')}`).toHaveLength(0);
  });

  it('no renderer file uses WebSocket for backend', () => {
    const violations = rendererFiles.filter(f => {
      const src = readFileSync(f, 'utf8');
      return src.includes('new WebSocket(') && src.includes('127.0.0.1');
    });
    expect(violations).toHaveLength(0);
  });

  it('no renderer file contains Authorization: Bearer header', () => {
    const violations = rendererFiles.filter(f => {
      const src = readFileSync(f, 'utf8');
      return src.includes("'Authorization'") && src.includes('Bearer') && src.includes('127.0.0.1');
    });
    expect(violations).toHaveLength(0);
  });

  it('no renderer file imports node:http directly', () => {
    const violations = rendererFiles.filter(f => {
      const src = readFileSync(f, 'utf8');
      return src.includes("from 'node:http'") || src.includes("require('http')");
    });
    expect(violations).toHaveLength(0);
  });

  it('no renderer file imports node:https directly', () => {
    const violations = rendererFiles.filter(f => {
      const src = readFileSync(f, 'utf8');
      return src.includes("from 'node:https'") || src.includes("require('https')");
    });
    expect(violations).toHaveLength(0);
  });

  it('no renderer file contains SOVEREIGN_BACKEND_AUTH_TOKEN', () => {
    const violations = rendererFiles.filter(f => readFileSync(f, 'utf8').includes('SOVEREIGN_BACKEND_AUTH_TOKEN'));
    expect(violations).toHaveLength(0);
  });
});
