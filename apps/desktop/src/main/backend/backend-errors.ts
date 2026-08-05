/**
 * Desktop backend integration error codes and safe messages — Step 20.
 * Stable public codes for renderer-facing error reporting.
 */

export const BackendErrorCodes = {
  EXECUTABLE_UNAVAILABLE:       'backend_executable_unavailable',
  SPAWN_FAILED:                 'backend_spawn_failed',
  START_TIMEOUT:                'backend_start_timeout',
  START_PROTOCOL_ERROR:         'backend_start_protocol_error',
  START_PROTOCOL_MISMATCH:      'backend_start_protocol_mismatch',
  SERVICE_MISMATCH:             'backend_service_mismatch',
  HOST_REJECTED:                'backend_host_rejected',
  PORT_REJECTED:                'backend_port_rejected',
  PID_MISMATCH:                 'backend_pid_mismatch',
  DUPLICATE_READY_DESCRIPTOR:   'backend_duplicate_ready_descriptor',
  PROCESS_EXITED:               'backend_process_exited',
  AUTHENTICATION_FAILED:        'backend_authentication_failed',
  READINESS_FAILED:             'backend_readiness_failed',
  METADATA_INVALID:             'backend_metadata_invalid',
  REQUEST_TIMEOUT:              'backend_request_timeout',
  RESPONSE_TOO_LARGE:           'backend_response_too_large',
  HEALTH_FAILED:                'backend_health_failed',
  RESTART_LIMIT_REACHED:        'backend_restart_limit_reached',
  SHUTDOWN_TIMEOUT:             'backend_shutdown_timeout',
  INTERNAL_ERROR:               'backend_internal_error',
} as const;

export type BackendErrorCode = typeof BackendErrorCodes[keyof typeof BackendErrorCodes];

/** Safe, actionable messages for renderer display. */
const SAFE_MESSAGES: Record<BackendErrorCode, string> = {
  backend_executable_unavailable:     'The backend service is not available in this environment.',
  backend_spawn_failed:               'The backend process could not be started.',
  backend_start_timeout:              'The backend service did not start in time.',
  backend_start_protocol_error:       'The backend service returned an unrecognised startup response.',
  backend_start_protocol_mismatch:    'The backend service protocol version is not supported.',
  backend_service_mismatch:           'The backend service identity does not match.',
  backend_host_rejected:              'The backend service reported an invalid host.',
  backend_port_rejected:              'The backend service reported an invalid port.',
  backend_pid_mismatch:               'The backend process ID does not match the started process.',
  backend_duplicate_ready_descriptor: 'The backend service sent duplicate startup signals.',
  backend_process_exited:             'The backend service stopped unexpectedly.',
  backend_authentication_failed:      'Authentication with the backend service failed.',
  backend_readiness_failed:           'The backend service is not accepting connections.',
  backend_metadata_invalid:           'The backend service returned unexpected capability data.',
  backend_request_timeout:            'The backend service did not respond in time.',
  backend_response_too_large:         'The backend service returned an oversized response.',
  backend_health_failed:              'The backend service health check failed.',
  backend_restart_limit_reached:      'The backend service reached its restart limit.',
  backend_shutdown_timeout:           'The backend service did not stop cleanly.',
  backend_internal_error:             'An internal backend integration error occurred.',
};

export function getSafeMessage(code: BackendErrorCode): string {
  return SAFE_MESSAGES[code] ?? 'An unexpected backend error occurred.';
}
