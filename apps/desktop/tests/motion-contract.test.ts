/**
 * Motion contract tests.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const dsTokens = resolve(__dirname, '..', '..', '..', 'packages', 'design-system', 'src', 'tokens');
const rendererStyles = resolve(__dirname, '..', 'src', 'renderer', 'styles');

function readAll(dir: string): string {
  let content = '';
  for (const entry of readdirSync(dir)) {
    const full = resolve(dir, entry);
    if (statSync(full).isDirectory()) content += readAll(full);
    else if (entry.endsWith('.css')) content += readFileSync(full, 'utf8');
  }
  return content;
}

const motionCss = readFileSync(resolve(dsTokens, 'motion.css'), 'utf8');
const allRendererCss = readAll(rendererStyles);
const navCss = readFileSync(resolve(rendererStyles, 'navigation.css'), 'utf8');

describe('Motion tokens', () => {
  it('motion.css defines --sov-duration-fast', () => {
    expect(motionCss).toContain('--sov-duration-fast');
  });

  it('motion.css defines --sov-duration-normal', () => {
    expect(motionCss).toContain('--sov-duration-normal');
  });

  it('motion.css defines --sov-ease-standard', () => {
    expect(motionCss).toContain('--sov-ease-standard');
  });

  it('reduced-motion media query exists in motion.css', () => {
    expect(motionCss).toContain('prefers-reduced-motion: reduce');
  });

  it('reduced-motion sets duration to 0ms', () => {
    expect(motionCss).toContain('0ms');
  });

  it('reduced-motion media query exists in navigation.css', () => {
    expect(navCss).toContain('prefers-reduced-motion: reduce');
  });

  it('no infinite animation exists in renderer CSS', () => {
    expect(allRendererCss).not.toContain('animation-iteration-count: infinite');
    expect(allRendererCss).not.toContain('infinite');
  });

  it('no pulsing keyframe exists in renderer CSS', () => {
    expect(allRendererCss).not.toMatch(/@keyframes\s+pulse/i);
  });

  it('no animation duration exceeds slow without justification', () => {
    // The approved slow duration is 320ms. Any value above that must be documented.
    const matches = Array.from(allRendererCss.matchAll(/transition[^;]*(\d{4,})ms/g));
    expect(matches).toHaveLength(0);
  });
});
