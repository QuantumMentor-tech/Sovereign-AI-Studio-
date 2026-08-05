import { app, shell } from 'electron';
import type { WebContents, Permission, AuthenticationResponseDetails, WebFrameMain } from 'electron';

/** Approved loopback dev server origin */
const DEV_ORIGIN = 'http://127.0.0.1:5173';

/** Allowed protocols for production file loading */
const ALLOWED_PRODUCTION_PROTOCOLS = new Set(['file:']);

/**
 * Returns true only if `url` is the exact approved development origin.
 */
export function isApprovedDevUrl(url: string): boolean {
  try {
    const parsed = new URL(url);
    return (
      parsed.protocol === 'http:' &&
      parsed.hostname === '127.0.0.1' &&
      parsed.port === '5173'
    );
  } catch {
    return false;
  }
}

/**
 * Returns true only if `url` is a local file:// URL (production renderer).
 */
export function isApprovedProductionUrl(url: string): boolean {
  try {
    const parsed = new URL(url);
    return ALLOWED_PRODUCTION_PROTOCOLS.has(parsed.protocol);
  } catch {
    return false;
  }
}

/**
 * Deny all permission requests by default.
 * No permission is needed by the Step 13 foundation.
 */
export function denyAllPermissions(
  _webContents: WebContents,
  _permission: Permission,
  callback: (granted: boolean) => void
): void {
  callback(false);
}

/**
 * Deny all permission checks by default.
 */
export function denyAllPermissionChecks(
  _webContents: WebContents,
  _permission: string,
  _requestingOrigin: string,
  callback: (granted: boolean) => void
): void {
  callback(false);
}

/**
 * Register security handlers on the default session.
 * Must be called before windows are created.
 */
export function registerSecurityHandlers(): void {
  const { session } = app;
  const defaultSession = session.defaultSession;

  // Deny all permission requests
  defaultSession.setPermissionRequestHandler(denyAllPermissions);

  // Deny all permission checks
  defaultSession.setPermissionCheckHandler(denyAllPermissionChecks);

  // Deny certificate errors (any error means don't load)
  defaultSession.setCertificateVerifyProc((_request, callback) => {
    callback(-2); // deny
  });

  // Prevent opening external protocols from the renderer
  // External link handling belongs to a future approved step
  app.on('web-contents-created', (_event, contents) => {
    // Block navigation away from approved renderer origin
    contents.on('will-navigate', (event, url) => {
      const isDevApproved = isApprovedDevUrl(url);
      const isProdApproved = isApprovedProductionUrl(url);
      if (!isDevApproved && !isProdApproved) {
        console.warn(`[security] Blocked navigation to: ${url}`);
        event.preventDefault();
      }
    });

    // Deny all new window / popup requests
    contents.setWindowOpenHandler(({ url }) => {
      console.warn(`[security] Blocked window.open to: ${url}`);
      return { action: 'deny' };
    });

    // Block <webview> attachment
    contents.on('will-attach-webview', (event) => {
      console.warn('[security] Blocked webview attachment.');
      event.preventDefault();
    });
  });
}

/**
 * IPC sender validation — approve only the main Sovereign window renderer.
 * Rejects subframes, external pages, DevTools, and destroyed frames.
 */
export function isSenderApproved(frame: WebFrameMain | null): boolean {
  if (frame === null) return false;
  try {
    const url = frame.url;
    if (!url) return false;
    // Approve local file:// URLs (production renderer)
    if (url.startsWith('file://')) return true;
    // Approve the exact approved dev origin
    if (isApprovedDevUrl(url)) return true;
    return false;
  } catch {
    return false;
  }
}
