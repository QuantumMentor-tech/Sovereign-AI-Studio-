import { BrowserWindow, app } from 'electron';
import { resolve } from 'node:path';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { isApprovedDevUrl } from './security-policy.js';

const __dirname = fileURLToPath(new URL('.', import.meta.url));

/** Dark background color matching the foundation token */
const BACKGROUND_COLOR = '#0a0d12';

/**
 * Determine where the renderer is served from.
 * Development: exact loopback dev URL (validated).
 * Production: local built HTML file.
 */
function resolveRendererUrl(): { url: string; isLocal: boolean } {
  const devUrl = process.env['SOVEREIGN_DEV_URL'];

  if (devUrl !== undefined && devUrl !== '') {
    if (!isApprovedDevUrl(devUrl)) {
      throw new Error(
        `[window] Rejected unsafe SOVEREIGN_DEV_URL: "${devUrl}". ` +
        'Only http://127.0.0.1:5173 is permitted.'
      );
    }
    return { url: devUrl, isLocal: false };
  }

  // Production: load built renderer HTML
  const htmlPath = resolve(__dirname, '..', '..', 'renderer', 'index.html');
  if (!existsSync(htmlPath)) {
    throw new Error(
      `[window] Production renderer not found at: ${htmlPath}. ` +
      'Run pnpm build:desktop first.'
    );
  }
  return { url: `file://${htmlPath.replaceAll('\\', '/')}`, isLocal: true };
}

/**
 * Create and configure the main application window.
 * Returns the BrowserWindow instance.
 */
export function createMainWindow(): BrowserWindow {
  const preloadPath = resolve(__dirname, '..', 'preload', 'preload.cjs');

  const win = new BrowserWindow({
    width: 1280,
    height: 800,
    minWidth: 900,
    minHeight: 600,
    show: false,
    backgroundColor: BACKGROUND_COLOR,
    frame: true,          // native OS title bar — required in Step 13
    title: 'Sovereign AI Studio',
    webPreferences: {
      nodeIntegration: false,          // renderer has no Node access
      contextIsolation: true,          // renderer and preload are isolated
      sandbox: true,                   // renderer runs in OS sandbox
      webSecurity: true,               // enforce same-origin and CSP
      allowRunningInsecureContent: false,
      webviewTag: false,               // <webview> is disabled
      preload: preloadPath,
    },
  });

  const { url, isLocal } = resolveRendererUrl();

  win.once('ready-to-show', () => {
    win.show();
  });

  win.webContents.on('render-process-gone', (_event, details) => {
    console.error('[window] Renderer process gone:', details.reason);
  });

  if (isLocal) {
    void win.loadURL(url);
  } else {
    void win.loadURL(url);
  }

  return win;
}
