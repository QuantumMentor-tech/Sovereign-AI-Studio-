/**
 * AppRuntimeInfo — the only IPC response contract in Step 13.
 * All fields are readonly. No secrets, no paths, no process dump.
 */

export type BackendConnectionStatus = 'not-configured';

export interface AppRuntimeInfo {
  readonly appName: string;
  readonly appVersion: string;
  readonly platform: string;
  readonly arch: string;
  readonly electronVersion: string;
  readonly chromiumVersion: string;
  readonly nodeVersion: string;
  readonly isDevelopment: boolean;
  readonly backendStatus: BackendConnectionStatus;
}
