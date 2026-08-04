/**
 * Brand identity tests.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));
const rendererRoot = resolve(__dirname, '..', 'src', 'renderer');
const dsRoot = resolve(__dirname, '..', '..', '..', 'packages', 'design-system', 'src', 'brand');

const productMarkSrc = readFileSync(resolve(rendererRoot, 'branding', 'product-mark.tsx'), 'utf8');
const brandCss = readFileSync(resolve(dsRoot, 'brand.css'), 'utf8');
const assetPolicy = readFileSync(resolve(dsRoot, 'BRAND_ASSET_POLICY.md'), 'utf8');

describe('Brand identity', () => {
  it('official product name is used correctly', () => {
    // Either full name or approved short form
    expect(productMarkSrc).toMatch(/Sovereign/);
  });

  it('product mark uses CSS variables for colors', () => {
    expect(productMarkSrc).toContain('var(--sov-');
  });

  it('no fake trademark symbol exists', () => {
    expect(productMarkSrc).not.toContain('™');
    expect(productMarkSrc).not.toContain('®');
    expect(productMarkSrc).not.toContain('©');
  });

  it('no external logo URL exists in product mark', () => {
    expect(productMarkSrc).not.toMatch(/https?:\/\//);
    expect(productMarkSrc).not.toContain('url(http');
  });

  it('no downloaded font URL exists in brand CSS', () => {
    expect(brandCss).not.toMatch(/https?:\/\//);
    expect(brandCss).not.toContain('@import url(http');
  });

  it('no external image URL exists in brand CSS', () => {
    expect(brandCss).not.toMatch(/url\(https?/i);
  });

  it('temporary mark status is documented in asset policy', () => {
    expect(assetPolicy).toContain('temporary');
    expect(assetPolicy.toLowerCase()).toContain('no approved official logo');
  });

  it('brand mark uses gradient tokens', () => {
    expect(brandCss).toContain('--sov-brand-mark-bg');
  });

  it('brand CSS defines product name token', () => {
    expect(brandCss).toContain('--sov-brand-name-color');
  });
});
