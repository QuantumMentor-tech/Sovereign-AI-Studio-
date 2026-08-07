/**
 * Maps internal error messages to safe public SafeError objects — Step 24.
 * Never exposes stack traces, paths, or secret values.
 */
import { type SafeError, makeSafeError } from './error-contracts.js';

const SAFE_MESSAGE_MAP: Record<string, string> = {
  authentication_failed:           'Authentication failed.',
  backend_authentication_failed:   'Authentication failed.',
  backend_unavailable:             'Backend service is unavailable.',
  backend_readiness_failed:        'Backend is not ready.',
  backend_request_timeout:         'Backend request timed out.',
  backend_response_too_large:      'Backend response exceeded size limit.',
  backend_service_mismatch:        'Backend service identity mismatch.',
  backend_start_protocol_mismatch: 'Backend protocol mismatch.',
  backend_metadata_invalid:        'Backend metadata could not be validated.',
  backend_stale_client:            'Backend client is stale — please wait.',
  service_not_ready:               'Service is not yet ready.',
  service_shutting_down:           'Service is shutting down.',
  job_not_found:                   'Job not found.',
  job_queue_full:                  'Job queue is full. Please try again.',
  job_cancelled:                   'Job was cancelled.',
  job_timed_out:                   'Job exceeded its allowed time.',
  job_execution_failed:            'Job encountered an error.',
  idempotency_conflict:            'Request ID conflict.',
  validation_failed:               'Request validation failed.',
  task_not_found:                  'Task type not found.',
  event_stream_disconnected:       'Event stream disconnected.',
  internal_error:                  'An internal error occurred.',
  internal_job_error:              'An internal job error occurred.',
};

/** Convert a thrown Error or string to a SafeError. Never leaks internal details. */
export function mapToSafeError(
  err: unknown,
  opts: { correlation_id?: string; request_id?: string } = {},
): SafeError {
  const raw = err instanceof Error ? err.message : String(err ?? 'unknown_error');
  // Strip any prefix like 'Error: '
  const code = raw.replace(/^Error:\s*/i, '').trim().toLowerCase().replace(/\s+/g, '_');
  const message = SAFE_MESSAGE_MAP[code] ?? 'An unexpected error occurred.';
  return makeSafeError(code, message, opts);
}

export function getSafeMessage(code: string): string {
  return SAFE_MESSAGE_MAP[code] ?? 'An unexpected error occurred.';
}
