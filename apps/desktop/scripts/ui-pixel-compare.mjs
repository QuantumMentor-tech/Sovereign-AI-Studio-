/**
 * ui-pixel-compare.mjs — dependency-free pixel comparison using Electron nativeImage.
 *
 * Uses Electron nativeImage to:
 * - Decode PNG files
 * - Read bitmap data
 * - Compare image dimensions
 * - Compare pixel RGBA channels
 * - Generate visual-difference images
 *
 * No external image-processing dependency.
 */

import { nativeImage } from 'electron';

// ---------------------------------------------------------------------------
// Default thresholds
// ---------------------------------------------------------------------------

export const DEFAULT_THRESHOLDS = {
  /** Maximum per-channel RGBA difference (0–255) */
  maxChannelDiff: 24,
  /** Maximum changed-pixel ratio (0–1) */
  maxChangedPixelRatio: 0.01,
  /** Maximum average normalized difference (0–1) */
  maxAvgNormalizedDiff: 0.004,
};

// ---------------------------------------------------------------------------
// Comparison result schema
// ---------------------------------------------------------------------------

/**
 * @typedef {Object} PixelCompareResult
 * @property {boolean} passed
 * @property {string} failureReason
 * @property {number} changedPixelCount
 * @property {number} totalPixelCount
 * @property {number} changedPixelRatio
 * @property {number} avgNormalizedDiff
 * @property {number} maxObservedChannelDiff
 * @property {number} width
 * @property {number} height
 * @property {Buffer|null} diffBitmapBuffer — bitmap bytes of the diff image
 */

// ---------------------------------------------------------------------------
// Main comparison function
// ---------------------------------------------------------------------------

/**
 * Compare two PNG file paths using nativeImage.
 *
 * @param {string} expectedPath
 * @param {string} actualPath
 * @param {typeof DEFAULT_THRESHOLDS} thresholds
 * @returns {PixelCompareResult}
 */
export function compareImages(expectedPath, actualPath, thresholds = DEFAULT_THRESHOLDS) {
  const expected = nativeImage.createFromPath(expectedPath);
  const actual   = nativeImage.createFromPath(actualPath);

  const expectedSize = expected.getSize();
  const actualSize   = actual.getSize();

  if (expectedSize.width !== actualSize.width || expectedSize.height !== actualSize.height) {
    return {
      passed: false,
      failureReason: `Dimension mismatch: expected ${expectedSize.width}x${expectedSize.height}, got ${actualSize.width}x${actualSize.height}`,
      changedPixelCount: -1,
      totalPixelCount: -1,
      changedPixelRatio: 1,
      avgNormalizedDiff: 1,
      maxObservedChannelDiff: 255,
      width: actualSize.width,
      height: actualSize.height,
      diffBitmapBuffer: null,
    };
  }

  const { width, height } = expectedSize;

  // getBitmap() returns a raw RGBA buffer
  const expBuf = expected.getBitmap();
  const actBuf = actual.getBitmap();
  const totalPixels = width * height;
  const diffBuf = Buffer.alloc(expBuf.length);

  let changedPixelCount = 0;
  let totalAbsDiff = 0;
  let maxObservedChannelDiff = 0;

  for (let i = 0; i < expBuf.length; i += 4) {
    const eR = expBuf[i];
    const eG = expBuf[i + 1];
    const eB = expBuf[i + 2];
    const eA = expBuf[i + 3];

    const aR = actBuf[i];
    const aG = actBuf[i + 1];
    const aB = actBuf[i + 2];
    const aA = actBuf[i + 3];

    const dR = Math.abs(eR - aR);
    const dG = Math.abs(eG - aG);
    const dB = Math.abs(eB - aB);
    const dA = Math.abs(eA - aA);

    const maxCh = Math.max(dR, dG, dB, dA);
    if (maxCh > maxObservedChannelDiff) maxObservedChannelDiff = maxCh;

    totalAbsDiff += dR + dG + dB + dA;

    const isChanged = maxCh > thresholds.maxChannelDiff;
    if (isChanged) {
      changedPixelCount++;
      // Highlight changed pixels in magenta
      diffBuf[i]     = 255; // R
      diffBuf[i + 1] = 0;   // G
      diffBuf[i + 2] = 128; // B
      diffBuf[i + 3] = 255; // A
    } else {
      // Unchanged pixels become dim grayscale
      const avg = Math.round((eR + eG + eB) / 3);
      const dimmed = Math.round(avg * 0.4);
      diffBuf[i]     = dimmed;
      diffBuf[i + 1] = dimmed;
      diffBuf[i + 2] = dimmed;
      diffBuf[i + 3] = eA;
    }
  }

  // 4 channels * 255 max = max possible total diff per pixel
  const maxPossibleDiff = totalPixels * 4 * 255;
  const avgNormalizedDiff = maxPossibleDiff > 0 ? totalAbsDiff / maxPossibleDiff : 0;
  const changedPixelRatio = totalPixels > 0 ? changedPixelCount / totalPixels : 0;

  const passedPixelRatio   = changedPixelRatio    <= thresholds.maxChangedPixelRatio;
  const passedAvgDiff      = avgNormalizedDiff    <= thresholds.maxAvgNormalizedDiff;
  const passed = passedPixelRatio && passedAvgDiff;

  let failureReason = '';
  if (!passed) {
    const reasons = [];
    if (!passedPixelRatio) reasons.push(`changed-pixel ratio ${changedPixelRatio.toFixed(6)} exceeds ${thresholds.maxChangedPixelRatio}`);
    if (!passedAvgDiff)    reasons.push(`avg normalized diff ${avgNormalizedDiff.toFixed(6)} exceeds ${thresholds.maxAvgNormalizedDiff}`);
    failureReason = reasons.join('; ');
  }

  return {
    passed,
    failureReason,
    changedPixelCount,
    totalPixelCount: totalPixels,
    changedPixelRatio,
    avgNormalizedDiff,
    maxObservedChannelDiff,
    width,
    height,
    diffBitmapBuffer: diffBuf,
  };
}

// ---------------------------------------------------------------------------
// Compare two nativeImage instances directly (for in-memory use)
// ---------------------------------------------------------------------------

export function compareNativeImages(expectedImg, actualImg, thresholds = DEFAULT_THRESHOLDS) {
  const expectedSize = expectedImg.getSize();
  const actualSize   = actualImg.getSize();

  if (expectedSize.width !== actualSize.width || expectedSize.height !== actualSize.height) {
    return {
      passed: false,
      failureReason: `Dimension mismatch: expected ${expectedSize.width}x${expectedSize.height}, got ${actualSize.width}x${actualSize.height}`,
      changedPixelCount: -1,
      totalPixelCount: -1,
      changedPixelRatio: 1,
      avgNormalizedDiff: 1,
      maxObservedChannelDiff: 255,
      width: actualSize.width,
      height: actualSize.height,
      diffBitmapBuffer: null,
    };
  }

  const { width, height } = expectedSize;
  const expBuf = expectedImg.getBitmap();
  const actBuf = actualImg.getBitmap();
  const totalPixels = width * height;
  const diffBuf = Buffer.alloc(expBuf.length);

  let changedPixelCount = 0;
  let totalAbsDiff = 0;
  let maxObservedChannelDiff = 0;

  for (let i = 0; i < expBuf.length; i += 4) {
    const dR = Math.abs(expBuf[i]     - actBuf[i]);
    const dG = Math.abs(expBuf[i + 1] - actBuf[i + 1]);
    const dB = Math.abs(expBuf[i + 2] - actBuf[i + 2]);
    const dA = Math.abs(expBuf[i + 3] - actBuf[i + 3]);

    const maxCh = Math.max(dR, dG, dB, dA);
    if (maxCh > maxObservedChannelDiff) maxObservedChannelDiff = maxCh;
    totalAbsDiff += dR + dG + dB + dA;

    const isChanged = maxCh > thresholds.maxChannelDiff;
    if (isChanged) {
      changedPixelCount++;
      diffBuf[i] = 255; diffBuf[i + 1] = 0; diffBuf[i + 2] = 128; diffBuf[i + 3] = 255;
    } else {
      const avg = Math.round((expBuf[i] + expBuf[i + 1] + expBuf[i + 2]) / 3);
      const dimmed = Math.round(avg * 0.4);
      diffBuf[i] = dimmed; diffBuf[i + 1] = dimmed; diffBuf[i + 2] = dimmed; diffBuf[i + 3] = expBuf[i + 3];
    }
  }

  const maxPossibleDiff = totalPixels * 4 * 255;
  const avgNormalizedDiff = maxPossibleDiff > 0 ? totalAbsDiff / maxPossibleDiff : 0;
  const changedPixelRatio = totalPixels > 0 ? changedPixelCount / totalPixels : 0;

  const passed = changedPixelRatio <= thresholds.maxChangedPixelRatio && avgNormalizedDiff <= thresholds.maxAvgNormalizedDiff;
  const failureReason = passed ? '' : `ratio=${changedPixelRatio.toFixed(6)}, avgDiff=${avgNormalizedDiff.toFixed(6)}`;

  return { passed, failureReason, changedPixelCount, totalPixelCount: totalPixels,
           changedPixelRatio, avgNormalizedDiff, maxObservedChannelDiff, width, height, diffBitmapBuffer: diffBuf };
}

// ---------------------------------------------------------------------------
// Create a PNG diff image from a bitmap buffer
// ---------------------------------------------------------------------------

export function createDiffImage(diffBitmapBuffer, width, height) {
  // nativeImage.createFromBitmap requires BGRA on some platforms.
  // Use createEmpty and addRepresentation if bitmap format is ambiguous.
  // For safety, we write RGBA as-is and let nativeImage handle it.
  return nativeImage.createFromBitmap(diffBitmapBuffer, { width, height, scaleFactor: 1.0 });
}
