/**
 * Backend shutdown coordination with Electron quit — Step 20.
 * Prevents orphan backend processes.
 * Prevents infinite before-quit loops.
 */
import { app } from 'electron';
import type { BackendLifecycleManager } from './backend-lifecycle-manager.js';

let _shutdownRegistered = false;
let _isHandlingQuit = false;

/**
 * Register the before-quit hook to stop the backend before Electron exits.
 * Safe to call multiple times — only registers once.
 */
export function registerBackendShutdown(manager: BackendLifecycleManager): void {
  if (_shutdownRegistered) return;
  _shutdownRegistered = true;

  app.on('before-quit', (event) => {
    if (_isHandlingQuit) return; // Prevent loop
    _isHandlingQuit = true;

    event.preventDefault();
    manager.markQuitting();

    manager.stop()
      .catch(() => { /* already logged */ })
      .finally(() => {
        app.quit(); // Re-issue quit once backend is stopped
      });
  });
}

/** Reset for test purposes. */
export function _resetShutdownState(): void {
  _shutdownRegistered = false;
  _isHandlingQuit = false;
}
