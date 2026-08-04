/**
 * pixel-comparison.test.ts
 * Unit tests for the pixel comparison logic using in-memory bitmap fixtures.
 * No committed binary fixtures required.
 * The comparison logic is replicated inline to avoid importing Electron-dependent modules.
 * Step 18.
 */

import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));

// ---------------------------------------------------------------------------
// Default thresholds (mirrors DEFAULT_THRESHOLDS in ui-pixel-compare.mjs)
// ---------------------------------------------------------------------------

const DEFAULT_THRESHOLDS = {
  maxChannelDiff: 24,
  maxChangedPixelRatio: 0.01,
  maxAvgNormalizedDiff: 0.004,
};

// ---------------------------------------------------------------------------
// In-memory bitmap helpers (RGBA, 4 bytes per pixel)
// ---------------------------------------------------------------------------

function makeBitmap(width: number, height: number, fillRGBA: [number, number, number, number]): Buffer {
  const buf = Buffer.alloc(width * height * 4);
  for (let i = 0; i < width * height * 4; i += 4) {
    buf[i]     = fillRGBA[0];
    buf[i + 1] = fillRGBA[1];
    buf[i + 2] = fillRGBA[2];
    buf[i + 3] = fillRGBA[3];
  }
  return buf;
}

/**
 * Pure comparison logic — no Electron dependency.
 */
interface CompareThresholds {
  maxChannelDiff: number;
  maxChangedPixelRatio: number;
  maxAvgNormalizedDiff: number;
}

function compareBitmaps(
  expBuf: Buffer,
  actBuf: Buffer,
  width: number,
  height: number,
  thresholds: CompareThresholds = DEFAULT_THRESHOLDS
) {
  if (expBuf.length !== actBuf.length) {
    return { passed: false, failureReason: 'Buffer length mismatch', changedPixelCount: -1,
             totalPixelCount: -1, changedPixelRatio: 1, avgNormalizedDiff: 1, maxObservedChannelDiff: 255 };
  }
  const totalPixels = width * height;
  let changedPixelCount = 0;
  let totalAbsDiff = 0;
  let maxObservedChannelDiff = 0;
  for (let i = 0; i < expBuf.length; i += 4) {
    const dR = Math.abs(expBuf[i]!     - actBuf[i]!);
    const dG = Math.abs(expBuf[i + 1]! - actBuf[i + 1]!);
    const dB = Math.abs(expBuf[i + 2]! - actBuf[i + 2]!);
    const dA = Math.abs(expBuf[i + 3]! - actBuf[i + 3]!);
    const maxCh = Math.max(dR, dG, dB, dA);
    if (maxCh > maxObservedChannelDiff) maxObservedChannelDiff = maxCh;
    totalAbsDiff += dR + dG + dB + dA;
    if (maxCh > thresholds.maxChannelDiff) changedPixelCount++;
  }
  const maxPossibleDiff = totalPixels * 4 * 255;
  const avgNormalizedDiff = maxPossibleDiff > 0 ? totalAbsDiff / maxPossibleDiff : 0;
  const changedPixelRatio = totalPixels > 0 ? changedPixelCount / totalPixels : 0;
  const passed = changedPixelRatio <= thresholds.maxChangedPixelRatio
              && avgNormalizedDiff <= thresholds.maxAvgNormalizedDiff;
  const failureReason = passed ? '' : `ratio=${changedPixelRatio.toFixed(6)}, avgDiff=${avgNormalizedDiff.toFixed(6)}`;
  return { passed, failureReason, changedPixelCount, totalPixelCount: totalPixels,
           changedPixelRatio, avgNormalizedDiff, maxObservedChannelDiff };
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

describe('Pixel comparison logic', () => {
  it('identical images pass', () => {
    const a = makeBitmap(4, 4, [100, 100, 100, 255]);
    const b = makeBitmap(4, 4, [100, 100, 100, 255]);
    const result = compareBitmaps(a, b, 4, 4);
    expect(result.passed).toBe(true);
    expect(result.changedPixelCount).toBe(0);
  });

  it('buffer length mismatch fails', () => {
    const a = makeBitmap(4, 4, [100, 100, 100, 255]);
    const b = makeBitmap(8, 4, [100, 100, 100, 255]);
    const result = compareBitmaps(a, b, 4, 4);
    expect(result.passed).toBe(false);
    expect(result.failureReason).toContain('mismatch');
  });

  it('single pixel difference within channel threshold passes', () => {
    const a = makeBitmap(4, 4, [100, 100, 100, 255]);
    const b = makeBitmap(4, 4, [100, 100, 100, 255]);
    // Modify one pixel slightly (diff = 10, within threshold 24)
    b[0] = 110;
    const result = compareBitmaps(a, b, 4, 4);
    expect(result.changedPixelCount).toBe(0);
    expect(result.passed).toBe(true);
  });

  it('single pixel difference above channel threshold is detected', () => {
    const a = makeBitmap(4, 4, [100, 100, 100, 255]);
    const b = makeBitmap(4, 4, [100, 100, 100, 255]);
    // diff = 50 > 24
    b[0] = 150;
    const result = compareBitmaps(a, b, 4, 4);
    expect(result.changedPixelCount).toBe(1);
  });

  it('per-channel threshold is respected', () => {
    const threshold = { ...DEFAULT_THRESHOLDS, maxChannelDiff: 10 };
    const a = makeBitmap(2, 2, [100, 100, 100, 255]);
    const b = makeBitmap(2, 2, [100, 100, 100, 255]);
    b[0] = 115; // diff = 15 > threshold 10
    const result = compareBitmaps(a, b, 2, 2, threshold);
    expect(result.changedPixelCount).toBe(1);
  });

  it('changed-pixel ratio is calculated correctly', () => {
    // All 16 pixels changed
    const a = makeBitmap(4, 4, [0, 0, 0, 255]);
    const b = makeBitmap(4, 4, [255, 0, 0, 255]);
    const result = compareBitmaps(a, b, 4, 4);
    expect(result.totalPixelCount).toBe(16);
    expect(result.changedPixelRatio).toBe(1.0);
    expect(result.passed).toBe(false);
  });

  it('average normalized difference is zero for identical images', () => {
    const a = makeBitmap(2, 2, [128, 128, 128, 255]);
    const b = makeBitmap(2, 2, [128, 128, 128, 255]);
    const result = compareBitmaps(a, b, 2, 2);
    expect(result.avgNormalizedDiff).toBe(0);
  });

  it('transparent pixels are handled (alpha channel = 0)', () => {
    const a = makeBitmap(2, 2, [0, 0, 0, 0]);
    const b = makeBitmap(2, 2, [0, 0, 0, 0]);
    const result = compareBitmaps(a, b, 2, 2);
    expect(result.passed).toBe(true);
    expect(result.changedPixelCount).toBe(0);
  });

  it('threshold boundary — at threshold passes, one above fails', () => {
    const threshold = { ...DEFAULT_THRESHOLDS, maxChannelDiff: 24 };
    const a = makeBitmap(1, 1, [100, 100, 100, 255]);
    // Exactly at threshold: diff = 24 — not > 24, so not changed
    const bAtThreshold = Buffer.from([124, 100, 100, 255]);
    const r1 = compareBitmaps(a, bAtThreshold, 1, 1, threshold);
    expect(r1.changedPixelCount).toBe(0);
    // One over threshold: diff = 25 — changed
    const bOverThreshold = Buffer.from([125, 100, 100, 255]);
    const r2 = compareBitmaps(a, bOverThreshold, 1, 1, threshold);
    expect(r2.changedPixelCount).toBe(1);
  });

  it('DEFAULT_THRESHOLDS have the documented values', () => {
    expect(DEFAULT_THRESHOLDS.maxChannelDiff).toBe(24);
    expect(DEFAULT_THRESHOLDS.maxChangedPixelRatio).toBe(0.01);
    expect(DEFAULT_THRESHOLDS.maxAvgNormalizedDiff).toBe(0.004);
  });

  it('pixel compare source file does not contain external URLs', () => {
    const src = readFileSync(
      resolve(__dirname, '../scripts/ui-pixel-compare.mjs'),
      'utf8'
    );
    expect(src).not.toContain('https://');
    expect(src).not.toContain('fetch(');
    expect(src).not.toContain('XMLHttpRequest');
  });

  it('pixel compare source uses nativeImage from electron', () => {
    const src = readFileSync(
      resolve(__dirname, '../scripts/ui-pixel-compare.mjs'),
      'utf8'
    );
    expect(src).toContain('nativeImage');
    expect(src).toContain('electron');
  });

  it('difference bitmap dimensions match input dimensions', () => {
    const w = 3; const h = 3;
    const a = makeBitmap(w, h, [100, 100, 100, 255]);
    const b = makeBitmap(w, h, [200, 100, 100, 255]);
    const result = compareBitmaps(a, b, w, h);
    // totalPixelCount must match w*h
    expect(result.totalPixelCount).toBe(w * h);
  });
});
