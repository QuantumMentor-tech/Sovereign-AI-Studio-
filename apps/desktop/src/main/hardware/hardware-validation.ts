/**
 * Hardware IPC payload validation — Step 31.
 * Renderer sends no probe options, no paths, no executable names.
 */
import { isHardwareRefreshResult } from '../../shared/hardware-contracts.js';
import type { HardwareRefreshResult } from '../../shared/hardware-contracts.js';

export function validateHardwareResult(value: unknown): HardwareRefreshResult | null {
  if (!isHardwareRefreshResult(value)) return null;
  return value;
}
