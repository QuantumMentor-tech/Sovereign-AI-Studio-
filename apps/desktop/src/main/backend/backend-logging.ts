/**
 * Safe structured lifecycle logging for the backend integration — Step 20.
 * Approved fields only. Never logs token, env, host+port together with secrets,
 * raw stderr, or user paths.
 */

type LogLevel = 'info' | 'warn' | 'error';

interface SafeLogFields {
  event: string;
  status?: string;
  backendVersion?: string;
  apiProtocol?: string;
  durationMs?: number;
  errorCode?: string;
  autoRestartCount?: number;
}

function log(level: LogLevel, fields: SafeLogFields): void {
  const entry = JSON.stringify({
    timestamp: new Date().toISOString(),
    level: level.toUpperCase(),
    source: 'backend-lifecycle',
    ...fields,
  });
  if (level === 'error') {
    console.error(entry);
  } else if (level === 'warn') {
    console.warn(entry);
  } else {
    console.log(entry);
  }
}

export const backendLog = {
  startRequested:         ()                             => log('info',  { event: 'backend_start_requested' }),
  processSpawned:         ()                             => log('info',  { event: 'backend_process_spawned' }),
  descriptorReceived:     ()                             => log('info',  { event: 'backend_descriptor_received' }),
  readinessVerified:      ()                             => log('info',  { event: 'backend_readiness_verified' }),
  ready:                  (v: string, api: string)       => log('info',  { event: 'backend_ready', backendVersion: v, apiProtocol: api }),
  healthDegraded:         ()                             => log('warn',  { event: 'backend_health_degraded' }),
  healthRestored:         ()                             => log('info',  { event: 'backend_health_restored' }),
  processExited:          (code: string)                 => log('warn',  { event: 'backend_process_exited', errorCode: code }),
  autoRestartRequested:   (count: number)                => log('info',  { event: 'backend_automatic_restart_requested', autoRestartCount: count }),
  restartRequested:       ()                             => log('info',  { event: 'backend_restart_requested' }),
  stopRequested:          ()                             => log('info',  { event: 'backend_stop_requested' }),
  stopped:                ()                             => log('info',  { event: 'backend_stopped' }),
  startFailed:            (code: string)                 => log('error', { event: 'backend_start_failed', errorCode: code }),
  shutdownTimeout:        ()                             => log('warn',  { event: 'backend_shutdown_timeout', errorCode: 'backend_shutdown_timeout' }),
};

/**
 * Redact secret-like patterns from a stderr line before any processing.
 * Used for diagnostic ring buffer only — never forwarded to renderer.
 */
export function redactStderrLine(line: string): string {
  // Redact anything that looks like a bearer token or auth header value
  return line
    .replace(/Bearer\s+[A-Za-z0-9_\-=+/]{8,}/g, 'Bearer [REDACTED]')
    .replace(/AUTH_TOKEN["\s:=]+[^\s"]{8,}/gi, 'AUTH_TOKEN=[REDACTED]')
    .slice(0, 512); // cap line length
}
