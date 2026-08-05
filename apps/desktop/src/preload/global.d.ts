/**
 * Global type declarations for the preload bridge — Step 20.
 * Describes the shape of window.sovereign as exposed by contextBridge.
 * No token, host, port, PID, generic IPC, or internal details.
 */
import type { AppRuntimeInfo } from '../shared/contracts/app-runtime-info.js';
import type {
  BackendStatusSnapshot,
  BackendRestartResult,
} from '../shared/backend-contracts.js';

declare global {
  interface Window {
    sovereign: {
      /** Desktop runtime information bridge */
      readonly desktop: {
        /** Request AppRuntimeInfo from the main process. */
        getAppRuntimeInfo(): Promise<AppRuntimeInfo>;
      };
      /** Backend lifecycle bridge — sanitized status only */
      readonly backend: {
        /** Get the current sanitized backend status snapshot. */
        getStatus(): Promise<BackendStatusSnapshot>;
        /** Request a controlled backend restart. Returns sanitized result. */
        restart(): Promise<BackendRestartResult>;
        /**
         * Subscribe to status changes.
         * Returns an unsubscribe function — call it during component cleanup.
         */
        onStatusChanged(listener: (status: BackendStatusSnapshot) => void): () => void;
      };
    };
  }
}
