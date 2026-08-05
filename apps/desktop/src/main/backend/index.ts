/**
 * Backend main-process integration barrel — Step 20.
 * Exports only the types and functions needed by main.ts.
 */
export { BackendLifecycleManager } from './backend-lifecycle-manager.js';
export { registerBackendIpc } from './backend-ipc.js';
export { registerBackendShutdown } from './backend-shutdown.js';
export type { BackendLifecycleState } from './backend-lifecycle-manager.js';
