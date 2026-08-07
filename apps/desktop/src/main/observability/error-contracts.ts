/**
 * Main-process error contracts — Step 24.
 * Re-exports shared types; adds main-process-specific helpers.
 */
export {
  type SafeError,
  type ErrorCategory,
  getSafeErrorCategory,
  isSafeErrorRetryable,
  makeSafeError,
} from '../../shared/error-contracts.js';
