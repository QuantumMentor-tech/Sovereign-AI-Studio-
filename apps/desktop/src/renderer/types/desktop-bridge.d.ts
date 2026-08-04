/**
 * Type declarations for the preload bridge exposed on window.sovereign.
 * The renderer must compile without importing Electron.
 * Any attempt to use process, require, ipcRenderer, etc. will fail type checking.
 */

import type { AppRuntimeInfo } from '../../shared/contracts/app-runtime-info.js';

interface SovereignDesktopBridge {
  readonly getAppRuntimeInfo: () => Promise<AppRuntimeInfo>;
}

interface SovereignBridge {
  readonly desktop: SovereignDesktopBridge;
}

declare global {
  interface Window {
    readonly sovereign: SovereignBridge;
  }
}

export {};
