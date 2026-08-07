/**
 * Child-environment sanitization for the backend process.
 * Builds a fresh, minimal child environment.
 * Never mutates process.env.
 * Removes proxy variables, Python interpreter variables, and Node.js variables.
 */

/** Variables to preserve from the parent environment (OS/runtime resolution). */
const ALLOWED_KEYS = new Set([
  // Path resolution
  'PATH',
  'PATHEXT',
  // Windows system
  'SYSTEMROOT',
  'SYSTEMDRIVE',
  'WINDIR',
  'COMSPEC',
  // Temp directories
  'TEMP',
  'TMP',
  'TMPDIR',
  // Home / profile
  'HOME',
  'USERPROFILE',
  'LOCALAPPDATA',
  'APPDATA',
  // Locale
  'LANG',
  'LC_ALL',
  'LC_CTYPE',
]);

/** Variables to explicitly remove (even if somehow in allowed set). */
const BLOCKED_KEYS = new Set([
  // Node.js / Electron
  'NODE_OPTIONS',
  'ELECTRON_RUN_AS_NODE',
  // Python interpreter
  'PYTHONPATH',
  'PYTHONHOME',
  'PYTHONSTARTUP',
  'PYTHONINSPECT',
  'PYTHONWARNINGS',
  'PYTHONDONTWRITEBYTECODE',
  // Proxy (all casing variants)
  'HTTP_PROXY',
  'HTTPS_PROXY',
  'ALL_PROXY',
  'NO_PROXY',
  'http_proxy',
  'https_proxy',
  'all_proxy',
  'no_proxy',
  // Backend secrets from parent
  'SOVEREIGN_BACKEND_AUTH_TOKEN',
]);

export interface BackendChildEnvInput {
  readonly token: string;
  readonly logLevel?: string;
  readonly dataDir?: string;
  /** Allow tests to inject a fake parent environment */
  readonly parentEnv?: NodeJS.ProcessEnv;
}

/**
 * Build a sanitized child environment for the backend process.
 * Returns a fresh object — never mutates process.env.
 */
export function buildBackendChildEnv(input: BackendChildEnvInput): NodeJS.ProcessEnv {
  const parent = input.parentEnv ?? process.env;
  const child: NodeJS.ProcessEnv = {};

  // Preserve allowed keys from parent
  for (const key of ALLOWED_KEYS) {
    const value = parent[key];
    if (value !== undefined) {
      child[key] = value;
    }
  }

  // Remove any blocked keys that might have slipped in
  for (const key of BLOCKED_KEYS) {
    delete child[key];
  }

  // Add approved backend variables
  child['SOVEREIGN_BACKEND_HOST'] = '127.0.0.1';
  child['SOVEREIGN_BACKEND_PORT'] = '0';
  child['SOVEREIGN_BACKEND_AUTH_TOKEN'] = input.token;
  child['SOVEREIGN_BACKEND_LOG_LEVEL'] = input.logLevel ?? 'WARNING';
  child['SOVEREIGN_BACKEND_ENABLE_API_DOCS'] = 'false';

  // Step 25: inject trusted data directory if provided
  // Never accept renderer input — dataDir is resolved by main process only
  if (input.dataDir !== undefined && input.dataDir.length > 0) {
    child['SOVEREIGN_BACKEND_DATA_DIR'] = input.dataDir;
  }

  return child;
}
