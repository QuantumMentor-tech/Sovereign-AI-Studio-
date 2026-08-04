/**
 * Build contract tests — verifies source-level build configuration.
 */
import { describe, it, expect } from 'vitest';
import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const root = resolve(__dirname, '..');

describe('Build configuration files', () => {
  it('vite.main.config.ts exists', () => {
    expect(existsSync(resolve(root, 'vite.main.config.ts'))).toBe(true);
  });

  it('vite.preload.config.ts exists', () => {
    expect(existsSync(resolve(root, 'vite.preload.config.ts'))).toBe(true);
  });

  it('vite.renderer.config.ts exists', () => {
    expect(existsSync(resolve(root, 'vite.renderer.config.ts'))).toBe(true);
  });

  it('main entry point exists', () => {
    expect(existsSync(resolve(root, 'src/main/main.ts'))).toBe(true);
  });

  it('preload entry point exists', () => {
    expect(existsSync(resolve(root, 'src/preload/preload.ts'))).toBe(true);
  });

  it('renderer HTML entry exists', () => {
    expect(existsSync(resolve(root, 'src/renderer/index.html'))).toBe(true);
  });
});

describe('Renderer build config safety', () => {
  it('renderer config uses loopback host', () => {
    const config = readFileSync(resolve(root, 'vite.renderer.config.ts'), 'utf8');
    expect(config).toContain('127.0.0.1');
  });

  it('renderer config uses strict port', () => {
    const config = readFileSync(resolve(root, 'vite.renderer.config.ts'), 'utf8');
    expect(config).toContain('strictPort: true');
  });

  it('renderer config disables automatic browser opening', () => {
    const config = readFileSync(resolve(root, 'vite.renderer.config.ts'), 'utf8');
    expect(config).toContain('open: false');
  });

  it('renderer config does not reference public network host', () => {
    const config = readFileSync(resolve(root, 'vite.renderer.config.ts'), 'utf8');
    expect(config).not.toContain('host: true');
    expect(config).not.toContain("host: '0.0.0.0'");
  });
});

describe('Renderer HTML', () => {
  it('has no external script references', () => {
    const html = readFileSync(resolve(root, 'src/renderer/index.html'), 'utf8');
    expect(html).not.toMatch(/src=["']https?:\/\//i);
  });

  it('has no external stylesheet references', () => {
    const html = readFileSync(resolve(root, 'src/renderer/index.html'), 'utf8');
    expect(html).not.toMatch(/href=["']https?:\/\//i);
  });

  it('has a CSP meta tag', () => {
    const html = readFileSync(resolve(root, 'src/renderer/index.html'), 'utf8');
    expect(html).toContain('Content-Security-Policy');
  });

  it('CSP includes object-src none', () => {
    const html = readFileSync(resolve(root, 'src/renderer/index.html'), 'utf8');
    expect(html).toContain("object-src 'none'");
  });
});
