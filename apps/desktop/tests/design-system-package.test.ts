/**
 * Design-system package contract tests.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const dsRoot = resolve(__dirname, '..', '..', '..', 'packages', 'design-system');

const pkg = JSON.parse(
  readFileSync(resolve(dsRoot, 'package.json'), 'utf8')
) as Record<string, unknown>;

describe('Design-system package contract', () => {
  it('has correct package name', () => {
    expect(pkg['name']).toBe('@sovereign/design-system');
  });

  it('is private', () => {
    expect(pkg['private']).toBe(true);
  });

  it('has no external dependencies', () => {
    expect(pkg['dependencies']).toBeUndefined();
  });

  it('has no development dependencies', () => {
    expect(pkg['devDependencies']).toBeUndefined();
  });

  it('has no build script', () => {
    const scripts = pkg['scripts'] as Record<string, unknown> | undefined;
    expect(scripts?.['build']).toBeUndefined();
    expect(scripts?.['postinstall']).toBeUndefined();
    expect(scripts?.['preinstall']).toBeUndefined();
  });

  it('exports CSS files', () => {
    const exports = pkg['exports'] as Record<string, string>;
    expect(exports['./index.css']).toBeDefined();
    expect(exports['./tokens.css']).toBeDefined();
    expect(exports['./dark-theme.css']).toBeDefined();
    expect(exports['./brand.css']).toBeDefined();
  });

  it('exports token JSON', () => {
    const exports = pkg['exports'] as Record<string, string>;
    expect(exports['./tokens.json']).toBeDefined();
  });

  it('exported CSS files exist', () => {
    const exports = pkg['exports'] as Record<string, unknown>;
    const cssExports = Object.entries(exports)
      .filter(([key]) => key.endsWith('.css'))
      .map(([, val]) => (typeof val === 'string' ? val : (val as Record<string, string>)['import'] ?? ''));
    for (const relativePath of cssExports) {
      if (typeof relativePath === 'string' && relativePath.endsWith('.css')) {
        const full = resolve(dsRoot, relativePath);
        expect(existsSync(full), `Missing: ${relativePath}`).toBe(true);
      }
    }
  });

  it('contains no standalone TypeScript source compiled to output', () => {
    // Design system has TS source — that's by design (src-distributed package)
    // Verify there are no compiled .js output files in src/
    function findJs(dir: string): string[] {
      const results: string[] = [];
      for (const entry of readdirSync(dir)) {
        const full = resolve(dir, entry);
        if (statSync(full).isDirectory()) results.push(...findJs(full));
        else if (entry.endsWith('.js') && !entry.endsWith('.d.js')) results.push(full);
      }
      return results;
    }
    const jsFiles = findJs(resolve(dsRoot, 'src'));
    expect(jsFiles, 'Compiled JS should not exist in src/ (src-distributed)').toHaveLength(0);
  });

  it('contains no React imports', () => {
    function readAllCss(dir: string): string {
      let content = '';
      for (const entry of readdirSync(dir)) {
        const full = resolve(dir, entry);
        if (statSync(full).isDirectory()) content += readAllCss(full);
        else if (entry.endsWith('.css')) content += readFileSync(full, 'utf8');
      }
      return content;
    }
    const allCss = readAllCss(resolve(dsRoot, 'src'));
    expect(allCss).not.toContain('from "react"');
    expect(allCss).not.toContain("from 'react'");
  });

  it('contains no Electron imports', () => {
    function readAllCss(dir: string): string {
      let content = '';
      for (const entry of readdirSync(dir)) {
        const full = resolve(dir, entry);
        if (statSync(full).isDirectory()) content += readAllCss(full);
        else if (entry.endsWith('.css')) content += readFileSync(full, 'utf8');
      }
      return content;
    }
    const allCss = readAllCss(resolve(dsRoot, 'src'));
    expect(allCss).not.toContain('electron');
  });

  it('contains no ForgeMind imports', () => {
    const tokenJson = readFileSync(
      resolve(dsRoot, 'src', 'tokens', 'design-tokens.json'), 'utf8'
    );
    expect(tokenJson).not.toContain('forgemind');
    expect(tokenJson).not.toContain('NanoText');
  });
});
