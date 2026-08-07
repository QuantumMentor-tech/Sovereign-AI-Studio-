/**
 * Cross-layer safe error contracts — Step 24.
 * No exception types, stack traces, paths, or secrets.
 */

export type ErrorCategory =
  | 'authentication' | 'authorization' | 'validation'
  | 'not-found' | 'conflict' | 'capacity' | 'timeout'
  | 'cancellation' | 'unavailable' | 'dependency'
  | 'protocol' | 'integrity' | 'internal';

export interface SafeError {
  readonly code: string;
  readonly category: ErrorCategory;
  readonly message: string;
  readonly retryable: boolean;
  readonly correlation_id?: string | null;
  readonly request_id?: string | null;
}

/** Map main-process error message codes to SafeError category/retryability. */
const CATEGORY_MAP: Record<string, ErrorCategory> = {
  authentication_failed:            'authentication',
  host_not_allowed:                 'authorization',
  validation_failed:                'validation',
  invalid_request:                  'validation',
  request_too_large:                'validation',
  task_parameters_invalid:          'validation',
  not_found:                        'not-found',
  job_not_found:                    'not-found',
  task_not_found:                   'not-found',
  idempotency_conflict:             'conflict',
  cancellation_invalid_state:       'conflict',
  job_queue_full:                   'capacity',
  job_timed_out:                    'timeout',
  backend_request_timeout:          'timeout',
  job_cancelled:                    'cancellation',
  service_not_ready:                'unavailable',
  service_shutting_down:            'unavailable',
  backend_unavailable:              'unavailable',
  database_not_configured:          'dependency',
  event_stream_disconnected:        'dependency',
  backend_service_mismatch:         'protocol',
  backend_start_protocol_mismatch:  'protocol',
  job_result_invalid:               'integrity',
  internal_error:                   'internal',
  internal_job_error:               'internal',
};

const RETRYABLE_CODES = new Set<string>([
  'job_queue_full',
  'backend_request_timeout',
  'backend_unavailable',
  'event_stream_disconnected',
  'service_not_ready',
]);

export function getSafeErrorCategory(code: string): ErrorCategory {
  return CATEGORY_MAP[code] ?? 'internal';
}

export function isSafeErrorRetryable(code: string): boolean {
  return RETRYABLE_CODES.has(code);
}

export function makeSafeError(
  code: string,
  message: string,
  opts: { correlation_id?: string; request_id?: string } = {},
): SafeError {
  return {
    code,
    category: getSafeErrorCategory(code),
    message,
    retryable: isSafeErrorRetryable(code),
    correlation_id: opts.correlation_id ?? null,
    request_id: opts.request_id ?? null,
  };
}
