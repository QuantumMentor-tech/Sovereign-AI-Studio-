import type { InterfaceDensity, MotionPreference } from './session-preferences-types.js';

const ALLOWED_DENSITY: ReadonlySet<InterfaceDensity> = new Set(['comfortable', 'compact']);
const ALLOWED_MOTION: ReadonlySet<MotionPreference> = new Set(['system', 'reduced']);

/**
 * Apply session preferences to the document root as data attributes.
 * Does not access storage. Does not modify security attributes.
 * Safe to call multiple times.
 */
export function applySessionPreferences(
  density: InterfaceDensity,
  motion: MotionPreference
): void {
  if (typeof document === 'undefined') return;

  const safeDensity: InterfaceDensity = ALLOWED_DENSITY.has(density) ? density : 'comfortable';
  const safeMotion: MotionPreference = ALLOWED_MOTION.has(motion) ? motion : 'system';

  document.documentElement.setAttribute('data-density', safeDensity);
  document.documentElement.setAttribute('data-motion', safeMotion);
}

/** Remove Step 17 data attributes (for test cleanup only). */
export function cleanupSessionPreferenceAttributes(): void {
  if (typeof document === 'undefined') return;
  document.documentElement.removeAttribute('data-density');
  document.documentElement.removeAttribute('data-motion');
}
