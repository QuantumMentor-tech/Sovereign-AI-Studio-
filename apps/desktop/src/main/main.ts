import { app } from 'electron';
import { registerSecurityHandlers } from './security-policy.js';
import { registerAppIpc } from './register-app-ipc.js';
import { createMainWindow } from './create-main-window.js';
import type { BrowserWindow } from 'electron';

/** Enable Electron security warnings in development */
if (process.env['NODE_ENV'] !== 'production') {
  process.env['ELECTRON_ENABLE_SECURITY_WARNINGS'] = 'true';
}

/** Enable sandbox for all renderer processes before readiness */
app.enableSandbox();

let mainWindow: BrowserWindow | null = null;
let cleanupIpc: (() => void) | null = null;

function init(): void {
  registerSecurityHandlers();
  cleanupIpc = registerAppIpc();

  app.on('window-all-closed', () => {
    // On Windows and Linux, quit when all windows are closed.
    // On macOS, keep the application in the dock.
    if (process.platform !== 'darwin') {
      app.quit();
    }
  });

  app.on('activate', () => {
    // macOS: recreate the window when the dock icon is clicked and no window exists.
    if (mainWindow === null || mainWindow.isDestroyed()) {
      mainWindow = createMainWindow();
    }
  });

  app.on('before-quit', () => {
    cleanupIpc?.();
  });
}

app.whenReady().then(() => {
  try {
    init();
    mainWindow = createMainWindow();
  } catch (err) {
    console.error('[main] Fatal startup error:', err instanceof Error ? err.message : String(err));
    app.exit(1);
  }
}).catch((err: unknown) => {
  console.error('[main] app.whenReady() rejected:', err instanceof Error ? err.message : String(err));
  process.exit(1);
});
