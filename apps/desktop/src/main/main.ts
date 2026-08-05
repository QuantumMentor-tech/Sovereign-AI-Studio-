import { app } from 'electron';
import { registerSecurityHandlers } from './security-policy.js';
import { registerAppIpc } from './register-app-ipc.js';
import { createMainWindow } from './create-main-window.js';
import { BackendLifecycleManager, registerBackendIpc, registerBackendShutdown } from './backend/index.js';
import { registerJobIpc } from './jobs/index.js';
import type { BrowserWindow } from 'electron';

/** Enable Electron security warnings in development */
if (process.env['NODE_ENV'] !== 'production') {
  process.env['ELECTRON_ENABLE_SECURITY_WARNINGS'] = 'true';
}

/** Enable sandbox for all renderer processes before readiness */
app.enableSandbox();

let mainWindow: BrowserWindow | null = null;
let cleanupIpc: (() => void) | null = null;
let cleanupBackendIpc: (() => void) | null = null;
let cleanupJobIpc: (() => void) | null = null;
let backendManager: BackendLifecycleManager | null = null;

function init(): void {
  registerSecurityHandlers();
  cleanupIpc = registerAppIpc();

  // Create backend lifecycle manager
  backendManager = new BackendLifecycleManager();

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
    cleanupBackendIpc?.();
    cleanupJobIpc?.();
  });
}

app.whenReady().then(() => {
  try {
    init();

    // Register backend IPC (must happen before window creation so renderer can subscribe)
    cleanupBackendIpc = registerBackendIpc(
      backendManager!,
      () => mainWindow,
    );

    // Register job IPC
    cleanupJobIpc = registerJobIpc(backendManager!);

    // Register graceful shutdown coordination
    registerBackendShutdown(backendManager!);

    // Create the main window — does NOT wait for backend startup
    mainWindow = createMainWindow();

    // Start backend asynchronously — window is already visible
    void backendManager!.start().catch((err: unknown) => {
      console.error('[main] Backend start error:', err instanceof Error ? err.message : String(err));
    });

  } catch (err) {
    console.error('[main] Fatal startup error:', err instanceof Error ? err.message : String(err));
    app.exit(1);
  }
}).catch((err: unknown) => {
  console.error('[main] app.whenReady() rejected:', err instanceof Error ? err.message : String(err));
  process.exit(1);
});
